import { spawn, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdir, writeFile } from "node:fs/promises";
import { setTimeout as sleep } from "node:timers/promises";

import { getFreePort, waitForHttp, waitUntil } from "./process.mjs";

const EDGE_EXECUTABLES = [
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  "/usr/bin/microsoft-edge",
  "/usr/bin/microsoft-edge-stable",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
];

export function findBrowserExecutable() {
  if (process.env.E2E_BROWSER_PATH && existsSync(process.env.E2E_BROWSER_PATH)) {
    return process.env.E2E_BROWSER_PATH;
  }
  const found = EDGE_EXECUTABLES.find((candidate) => existsSync(candidate));
  if (!found) {
    throw new Error(
      "No local Chromium-based browser found; set E2E_BROWSER_PATH to the executable",
    );
  }
  return found;
}

function killProcessTree(child) {
  if (!child || child.exitCode !== null) {
    return;
  }
  if (process.platform === "win32") {
    spawnSync("taskkill", ["/pid", String(child.pid), "/T", "/F"], {
      stdio: "ignore",
    });
  } else {
    child.kill("SIGTERM");
  }
}

export class BrowserPage {
  constructor(socket) {
    this.socket = socket;
    this.nextId = 1;
    this.pending = new Map();
    this.contextEvents = [];
    socket.addEventListener("message", (event) => {
      const message = JSON.parse(event.data);
      if (message.id) {
        const waiter = this.pending.get(message.id);
        if (!waiter) {
          return;
        }
        this.pending.delete(message.id);
        if (message.error) {
          waiter.reject(
            new Error(`${waiter.method}: ${message.error.message ?? "CDP error"}`),
          );
        } else {
          waiter.resolve(message.result ?? {});
        }
      } else if (
        message.method === "Runtime.exceptionThrown" ||
        message.method === "Log.entryAdded"
      ) {
        this.contextEvents.push(message);
      }
    });
  }

  static async connect(webSocketUrl) {
    const socket = new WebSocket(webSocketUrl);
    await new Promise((resolve, reject) => {
      const onOpen = () => {
        cleanUp();
        resolve();
      };
      const onError = () => {
        cleanUp();
        reject(new Error("Unable to connect to the browser CDP socket"));
      };
      const cleanUp = () => {
        socket.removeEventListener("open", onOpen);
        socket.removeEventListener("error", onError);
      };
      socket.addEventListener("open", onOpen, { once: true });
      socket.addEventListener("error", onError, { once: true });
    });
    const page = new BrowserPage(socket);
    await page.send("Page.enable");
    await page.send("Runtime.enable");
    await page.send("Log.enable");
    await page.send("DOM.enable");
    await page.send("Emulation.setDeviceMetricsOverride", {
      width: 1440,
      height: 1200,
      deviceScaleFactor: 1,
      mobile: false,
    });
    return page;
  }

  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject, method });
      try {
        this.socket.send(JSON.stringify({ id, method, params }));
      } catch (error) {
        this.pending.delete(id);
        reject(error);
      }
    });
  }

  close() {
    try {
      this.socket.close();
    } catch {
      // The socket may already be closed when a scenario fails early.
    }
  }

  async enableDownloads(downloadPath) {
    try {
      await this.send("Browser.setDownloadBehavior", {
        behavior: "allow",
        downloadPath,
        eventsEnabled: false,
      });
    } catch {
      await this.send("Page.setDownloadBehavior", {
        behavior: "allow",
        downloadPath,
        eventsEnabled: false,
      });
    }
  }

  async evaluate(expression) {
    const response = await this.send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
      userGesture: true,
    });
    if (response.exceptionDetails) {
      const details = response.exceptionDetails;
      throw new Error(
        details.exception?.description ??
          details.text ??
          "Browser evaluation failed",
      );
    }
    return response.result?.value;
  }

  async bodyText() {
    return (await this.evaluate("document.body?.innerText ?? ''")) ?? "";
  }

  async navigate(url) {
    const navigationToken = `navigation-${Date.now()}-${Math.random()}`;
    try {
      await this.evaluate(
        `window.__e2eNavigationToken = ${JSON.stringify(navigationToken)}; true`,
      );
    } catch {
      // Initial about:blank documents may not expose a usable Runtime context yet.
    }
    await this.send("Page.navigate", { url });
    const expectedHref = new URL(url).href;
    await waitUntil(
      async () => {
        try {
          const state = await this.evaluate(`({
            token: window.__e2eNavigationToken ?? null,
            ready: document.readyState,
            href: location.href,
          })`);
          return (
            Boolean(state) &&
            state.token !== navigationToken &&
            state.ready === "complete" &&
            state.href === expectedHref
          );
        } catch {
          return false;
        }
      },
      { timeoutMs: 30_000, message: `navigation complete: ${url}` },
    );
  }

  async waitFor(expression, description = expression, timeoutMs = 20_000) {
    return waitUntil(
      async () => Boolean(await this.evaluate(expression)),
      { timeoutMs, message: description },
    );
  }

  async waitForText(text, timeoutMs = 20_000) {
    return this.waitFor(
      `(document.body?.innerText ?? "").includes(${JSON.stringify(text)})`,
      `visible text: ${text}`,
      timeoutMs,
    );
  }

  async waitForAnyText(texts, timeoutMs = 20_000) {
    const encoded = JSON.stringify(texts);
    return this.waitFor(
      `(() => {
        const body = document.body?.innerText ?? "";
        return ${encoded}.some((text) => body.includes(text));
      })()`,
      `any visible text: ${texts.join(" / ")}`,
      timeoutMs,
    );
  }

  async clickText(text, { rootSelector = "body", exact = true } = {}) {
    return this.evaluate(`(() => {
      const root = document.querySelector(${JSON.stringify(rootSelector)});
      if (!root) throw new Error("root not found: " + ${JSON.stringify(rootSelector)});
      const expected = ${JSON.stringify(text)};
      const candidates = [...root.querySelectorAll("button, a, [role='button']")];
      const normalize = (value) => (value ?? "").replace(/\\s+/g, " ").trim();
      const target = candidates.find((element) =>
        ${exact ? "normalize(element.innerText) === expected" : "normalize(element.innerText).includes(expected)"}
      );
      if (!target) {
        const visible = candidates
          .map((element) => normalize(element.innerText))
          .filter(Boolean)
          .slice(0, 20)
          .join(" | ");
        throw new Error("button not found: " + expected + " — visible: " + visible);
      }
      if (target.disabled || target.getAttribute("aria-disabled") === "true") {
        throw new Error("button is disabled: " + expected);
      }
      target.click();
      return true;
    })()`);
  }

  async clickSelector(selector) {
    return this.evaluate(`(() => {
      const element = document.querySelector(${JSON.stringify(selector)});
      if (!element) throw new Error("element not found: " + ${JSON.stringify(selector)});
      if (element.disabled) throw new Error("element is disabled: " + ${JSON.stringify(selector)});
      element.click();
      return true;
    })()`);
  }

  async fill(selector, value) {
    const kind = await this.evaluate(`(() => {
      const element = document.querySelector(${JSON.stringify(selector)});
      if (!element) throw new Error("field not found: " + ${JSON.stringify(selector)});
      if (element instanceof HTMLSelectElement) {
        const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
        setter.call(element, ${JSON.stringify(value)});
        element.dispatchEvent(new Event("change", { bubbles: true }));
        return "select";
      }
      if (!(element instanceof HTMLInputElement || element instanceof HTMLTextAreaElement)) {
        throw new Error("unsupported field type for " + ${JSON.stringify(selector)});
      }
      element.focus();
      element.select();
      return "text";
    })()`);
    if (kind === "select") {
      return;
    }
    await this.send("Input.insertText", { text: value });
    return this.evaluate(`(() => {
      const element = document.querySelector(${JSON.stringify(selector)});
      if (!element) throw new Error("field disappeared: " + ${JSON.stringify(selector)});
      element.dispatchEvent(new Event("change", { bubbles: true }));
      element.blur();
      return element.value;
    })()`);
  }

  async clickCheckboxByLabel(text, scopeSelector = "body") {
    return this.evaluate(`(() => {
      const scope = document.querySelector(${JSON.stringify(scopeSelector)});
      if (!scope) throw new Error("scope not found: " + ${JSON.stringify(scopeSelector)});
      const label = [...scope.querySelectorAll("label")].find((item) =>
        (item.innerText ?? "").includes(${JSON.stringify(text)})
      );
      const input = label?.querySelector("input[type='checkbox']");
      if (!input) throw new Error("checkbox label not found: " + ${JSON.stringify(text)});
      input.click();
      return input.checked;
    })()`);
  }

  async setFiles(selector, absolutePaths) {
    const { root } = await this.send("DOM.getDocument", {
      depth: 1,
      pierce: true,
    });
    const { nodeId } = await this.send("DOM.querySelector", {
      nodeId: root.nodeId,
      selector,
    });
    if (!nodeId) {
      throw new Error(`file input not found: ${selector}`);
    }
    await this.send("DOM.setFileInputFiles", {
      nodeId,
      files: absolutePaths,
    });
    // Headless Edge can populate the file list without firing the React
    // change handler. If the handler has not already disabled the input,
    // dispatch the same event a real file selection would send.
    await sleep(150);
    const alreadyHandling = await this.evaluate(
      `Boolean(document.querySelector(${JSON.stringify(selector)})?.disabled)`,
    );
    if (!alreadyHandling) {
      await this.evaluate(
        `document.querySelector(${JSON.stringify(selector)})?.dispatchEvent(new Event("change", { bubbles: true }))`,
      );
    }
  }

  async screenshot(filePath) {
    const { data } = await this.send("Page.captureScreenshot", {
      format: "png",
      fromSurface: true,
    });
    await writeFile(filePath, Buffer.from(data, "base64"));
  }
}

export async function launchBrowser({
  userDataDir,
  startUrl = "about:blank",
  extraArgs = [],
}) {
  const executable = findBrowserExecutable();
  const port = await getFreePort();
  await mkdir(userDataDir, { recursive: true });
  const child = spawn(
    executable,
    [
      "--headless=new",
      `--remote-debugging-port=${port}`,
      "--remote-allow-origins=*",
      `--user-data-dir=${userDataDir}`,
      "--no-first-run",
      "--no-default-browser-check",
      "--disable-gpu",
      "--disable-extensions",
      "--window-size=1440,1200",
      ...extraArgs,
      startUrl,
    ],
    { stdio: "ignore", windowsHide: true },
  );
  try {
    await waitForHttp(`http://127.0.0.1:${port}/json/version`, {
      timeoutMs: 20_000,
      label: "headless Edge CDP",
    });
    const target = await waitUntil(
      async () => {
        const response = await fetch(`http://127.0.0.1:${port}/json/list`);
        const targets = await response.json();
        return targets.find((item) => item.type === "page");
      },
      { timeoutMs: 20_000, message: "headless Edge page target" },
    );
    const page = await BrowserPage.connect(target.webSocketDebuggerUrl);
    return {
      page,
      port,
      async close() {
        try {
          page.close();
        } finally {
          if (child.exitCode === null) {
            killProcessTree(child);
          }
          await sleep(200);
        }
      },
    };
  } catch (error) {
    killProcessTree(child);
    throw error;
  }
}
