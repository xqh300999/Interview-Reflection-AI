import { spawn, spawnSync } from "node:child_process";
import { createWriteStream } from "node:fs";
import net from "node:net";
import path from "node:path";
import { setTimeout as sleep } from "node:timers/promises";

export async function getFreePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.once("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const address = server.address();
      const port = typeof address === "object" && address ? address.port : null;
      server.close((error) => {
        if (error) {
          reject(error);
        } else if (port === null) {
          reject(new Error("Unable to allocate a local TCP port"));
        } else {
          resolve(port);
        }
      });
    });
  });
}

export async function waitUntil(
  check,
  { timeoutMs = 30_000, intervalMs = 100, message = "condition" } = {},
) {
  const startedAt = Date.now();
  let lastError;
  while (Date.now() - startedAt < timeoutMs) {
    try {
      const result = await check();
      if (result) {
        return result;
      }
    } catch (error) {
      lastError = error;
    }
    await sleep(intervalMs);
  }
  const suffix = lastError ? ` (last error: ${lastError.message})` : "";
  throw new Error(`Timed out waiting for ${message}${suffix}`);
}

export async function waitForHttp(url, { timeoutMs = 60_000, label = url } = {}) {
  const startedAt = Date.now();
  let lastError;
  while (Date.now() - startedAt < timeoutMs) {
    try {
      const response = await fetch(url, {
        signal: AbortSignal.timeout(3_000),
        cache: "no-store",
      });
      await response.body?.cancel().catch(() => {});
      if (response.status < 500) {
        return response;
      }
      lastError = new Error(`HTTP ${response.status}`);
    } catch (error) {
      lastError = error;
    }
    await sleep(250);
  }
  throw new Error(`Timed out waiting for ${label}: ${lastError?.message ?? "unknown error"}`);
}

export function runCommand({
  command,
  args,
  cwd,
  env,
  timeoutMs = 120_000,
}) {
  return new Promise((resolve) => {
    const child = spawn(command, args, {
      cwd,
      env,
      windowsHide: true,
      stdio: ["ignore", "pipe", "pipe"],
    });
    let stdout = "";
    let stderr = "";
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      if (process.platform === "win32") {
        spawnSync("taskkill", ["/pid", String(child.pid), "/T", "/F"], {
          stdio: "ignore",
        });
      } else {
        child.kill("SIGKILL");
      }
    }, timeoutMs);
    child.stdout.on("data", (chunk) => {
      stdout += chunk.toString();
    });
    child.stderr.on("data", (chunk) => {
      stderr += chunk.toString();
    });
    child.on("error", (error) => {
      clearTimeout(timer);
      resolve({ code: null, stdout, stderr: `${stderr}${error.message}`, timedOut });
    });
    child.on("close", (code) => {
      clearTimeout(timer);
      resolve({ code, stdout, stderr, timedOut });
    });
  });
}

export function startManagedProcess({
  name,
  command,
  args,
  cwd,
  env,
  logDir,
}) {
  const logPath = path.join(logDir, `${name}.log`);
  const logStream = createWriteStream(logPath, { flags: "a" });
  const child = spawn(command, args, {
    cwd,
    env,
    windowsHide: true,
    stdio: ["ignore", "pipe", "pipe"],
  });
  let tail = "";
  const capture = (chunk) => {
    const text = chunk.toString();
    logStream.write(text);
    tail = `${tail}${text}`.slice(-12_000);
  };
  child.stdout.on("data", capture);
  child.stderr.on("data", capture);
  child.on("error", (error) => capture(`\n[spawn error] ${error.message}\n`));
  const finished = new Promise((resolve) => {
    child.once("close", (code, signal) => {
      logStream.end();
      resolve({ code, signal });
    });
  });

  return {
    name,
    child,
    logPath,
    tail: () => tail,
    finished,
    async stop() {
      if (child.exitCode !== null || child.signalCode !== null) {
        await finished;
        return;
      }
      if (process.platform === "win32") {
        spawnSync("taskkill", ["/pid", String(child.pid), "/T", "/F"], {
          stdio: "ignore",
        });
      } else {
        child.kill("SIGTERM");
      }
      const exited = await Promise.race([
        finished.then(() => true),
        sleep(5_000).then(() => false),
      ]);
      if (!exited && child.exitCode === null) {
        child.kill("SIGKILL");
      }
      await finished;
    },
  };
}
