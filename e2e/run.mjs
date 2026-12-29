import assert from "node:assert/strict";
import { createServer } from "node:http";
import { existsSync } from "node:fs";
import { mkdir, readdir, readFile, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { launchBrowser } from "./lib/cdp.mjs";
import {
  getFreePort,
  runCommand,
  startManagedProcess,
  waitForHttp,
  waitUntil,
} from "./lib/process.mjs";

const E2E_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(E2E_DIR, "..");
const BACKEND_DIR = path.join(REPO_ROOT, "backend");
const FRONTEND_DIR = path.join(REPO_ROOT, "frontend");

const RAW_TEXT = [
  "用户",
  "我们选择模块化单体。",
  "",
  "AI 评审",
  "为什么没有采用微服务？",
  "",
  "用户",
  "团队小，先保证本地事务一致性。",
  "",
  "AI 评审",
  "你个人具体负责什么？",
  "",
  "用户",
  "我负责接口和数据库迁移。",
].join("\n");

const runId = new Date().toISOString().replace(/\D/g, "").slice(0, 14);
const RUN_DIR = path.join(BACKEND_DIR, "runtime", "e2e-runs", `${runId}-${process.pid}`);
const ARTIFACT_DIR = path.join(RUN_DIR, "artifacts");
const DOWNLOAD_DIR = path.join(RUN_DIR, "downloads");
const DB_PATH = path.join(RUN_DIR, "e2e.db");
const API_TITLE = `D048 E2E ${runId}`;
const EDITED_GROUP_TITLE = `D048 修订问题组 ${runId}`;
const EDITED_QUESTION_TEXT = `D048 修订问题：为什么没有采用微服务？ ${runId}`;
const EDITED_ANSWER_TEXT = "D048 修订回答：团队小，先保证本地事务一致性。";
const RETRY_ANSWER_TEXT = "D048 重答：我们选择的模块化单体边界清楚，团队可以先把事务与接口约定做稳。";
const RETRY_SUMMARY_TEXT = "D048 重答补充：先说明约束，再给结论。";
const ASR_STUB_PREFIX = "E2E 本地 ASR stub 转写：我负责接口与数据库迁移";
const RECORDED_REFLECTION_TEXT = "E2E 录音转写编辑：先说明事务边界，再说明个人贡献。";
const UPLOADED_REFLECTION_TEXT = "E2E 上传转写编辑：先说约束，再说取舍，最后说结果。";
const AUDIO_REVIEW_TRANSCRIPT = [
  "AI 评审",
  "为什么先设计接口再拆分数据库迁移？",
  "",
  "用户",
  "我先梳理事务边界，再按表拆分迁移步骤。",
  "",
  "AI 评审",
  "你如何验证迁移可以回滚？",
  "",
  "用户",
  "先在测试库执行升级和降级，再核对数据。",
].join("\n");

function createSyntheticWav({ seconds = 4, sampleRate = 16_000 } = {}) {
  const sampleCount = seconds * sampleRate;
  const dataSize = sampleCount * 2;
  const wav = Buffer.alloc(44 + dataSize);
  wav.write("RIFF", 0);
  wav.writeUInt32LE(36 + dataSize, 4);
  wav.write("WAVE", 8);
  wav.write("fmt ", 12);
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20);
  wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(sampleRate, 24);
  wav.writeUInt32LE(sampleRate * 2, 28);
  wav.writeUInt16LE(2, 32);
  wav.writeUInt16LE(16, 34);
  wav.write("data", 36);
  wav.writeUInt32LE(dataSize, 40);
  for (let index = 0; index < sampleCount; index += 1) {
    const sample = Math.round(
      Math.sin((2 * Math.PI * 440 * index) / sampleRate) * 1_200,
    );
    wav.writeInt16LE(sample, 44 + index * 2);
  }
  return wav;
}

const pythonExecutable =
  process.env.E2E_PYTHON ??
  (process.platform === "win32"
    ? path.join(BACKEND_DIR, ".venv", "Scripts", "python.exe")
    : path.join(BACKEND_DIR, ".venv", "bin", "python"));
if (!existsSync(pythonExecutable)) {
  throw new Error(`Python executable not found: ${pythonExecutable}`);
}

let apiProcess;
let webProcess;
let browser;
let page;
let API_BASE;
let WEB_BASE;
let stepNumber = 0;
let asrStubServer;
let asrStubRequests = 0;
let asrStubDelayMs = 0;

async function step(name, action) {
  stepNumber += 1;
  const startedAt = Date.now();
  console.log(`\n[${String(stepNumber).padStart(2, "0")}] ${name}`);
  try {
    const result = await action();
    console.log(`    PASS (${((Date.now() - startedAt) / 1000).toFixed(2)}s)`);
    return result;
  } catch (error) {
    console.error(`    FAIL: ${error.stack ?? error.message}`);
    throw error;
  }
}

async function api(pathname, options = {}) {
  const response = await fetch(`${API_BASE}${pathname}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...(options.headers ?? {}),
    },
  });
  const body = await response.text();
  if (!response.ok) {
    throw new Error(`API ${response.status} ${response.url}: ${body.slice(0, 1_000)}`);
  }
  return body ? JSON.parse(body) : null;
}

function findGroup(session, id) {
  const group = session.question_groups.find((item) => item.id === id);
  if (!group) {
    throw new Error(`Question group ${id} is missing from the session response`);
  }
  return group;
}

function findQuestion(session, id) {
  for (const group of session.question_groups) {
    for (const question of group.questions) {
      if (question.id === id) {
        return question;
      }
    }
  }
  throw new Error(`Question ${id} is missing from the session response`);
}

async function waitForArticleText(text, timeoutMs = 20_000) {
  return page.waitFor(
    `[...document.querySelectorAll("article")].some((article) => (article.innerText ?? "").includes(${JSON.stringify(text)}))`,
    `an article containing: ${text}`,
    timeoutMs,
  );
}

async function waitForButtonEnabled(text, timeoutMs = 10_000) {
  return page.waitFor(
    `(() => {
      const button = [...document.querySelectorAll("button")].find((item) =>
        (item.innerText ?? "").replace(/\\s+/g, " ").trim() === ${JSON.stringify(text)}
      );
      return Boolean(button && !button.disabled);
    })()`,
    `enabled button: ${text}`,
    timeoutMs,
  );
}

async function waitForDownloadedFile(nameFilter, description, timeoutMs = 20_000) {
  return waitUntil(
    async () => {
      const names = await readdir(DOWNLOAD_DIR).catch(() => []);
      for (const name of names) {
        if (!name.endsWith(".crdownload") && nameFilter(name)) {
          const filePath = path.join(DOWNLOAD_DIR, name);
          const details = await stat(filePath).catch(() => null);
          if (details?.isFile() && details.size > 0) {
            return filePath;
          }
        }
      }
      return null;
    },
    { timeoutMs, message: description },
  );
}

async function clickArticleButton(articleText, buttonText) {
  return page.evaluate(`(() => {
    const article = [...document.querySelectorAll("article")].find((item) =>
      (item.innerText ?? "").includes(${JSON.stringify(articleText)})
    );
    if (!article) throw new Error("article not found: " + ${JSON.stringify(articleText)});
    const button = [...article.querySelectorAll("button")].find((item) =>
      (item.innerText ?? "").replace(/\\s+/g, " ").trim() === ${JSON.stringify(buttonText)}
    );
    if (!button) throw new Error("button not found in article: " + ${JSON.stringify(buttonText)});
    if (button.disabled) throw new Error("button is disabled: " + ${JSON.stringify(buttonText)});
    button.click();
    return true;
  })()`);
}

async function setArticleSelect(articleText, value) {
  return page.evaluate(`(() => {
    const article = [...document.querySelectorAll("article")].find((item) =>
      (item.innerText ?? "").includes(${JSON.stringify(articleText)})
    );
    if (!article) throw new Error("article not found: " + ${JSON.stringify(articleText)});
    const select = article.querySelector("select");
    if (!select) throw new Error("select not found in article");
    const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
    setter.call(select, ${JSON.stringify(String(value))});
    select.dispatchEvent(new Event("change", { bubbles: true }));
    return select.value;
  })()`);
}

async function markReflectionControls(articleSelector) {
  return page.evaluate(`(() => {
    const article = document.querySelector(${JSON.stringify(articleSelector)});
    if (!article) throw new Error("reflection article not found");
    const section = article.querySelector('section[aria-label="语音反思"]');
    if (!section) throw new Error("reflection section not found");
    const textarea = section.querySelector("textarea");
    const fileInput = section.querySelector('input[type="file"]');
    const rating = section.querySelector("select");
    if (!textarea || !fileInput || !rating) {
      throw new Error("reflection controls not found");
    }
    textarea.setAttribute("data-e2e-reflection-transcript", "1");
    fileInput.setAttribute("data-e2e-reflection-audio", "1");
    rating.setAttribute("data-e2e-reflection-rating", "1");
    return true;
  })()`);
}

async function reflectionTranscriptValue(articleSelector) {
  return page.evaluate(`(() => {
    const article = document.querySelector(${JSON.stringify(articleSelector)});
    const textarea = article?.querySelector('section[aria-label="语音反思"] textarea');
    return textarea?.value ?? "";
  })()`);
}

async function startAsrStub() {
  asrStubServer = createServer(async (request, response) => {
    if (request.method !== "POST" || request.url !== "/v1/chat/completions") {
      response.writeHead(404, { "Content-Type": "text/plain" });
      response.end("not found");
      return;
    }
    for await (const _chunk of request) {
      // Consume the request body so the client can reuse its connection.
    }
    asrStubRequests += 1;
    if (asrStubDelayMs > 0) {
      await new Promise((resolve) => setTimeout(resolve, asrStubDelayMs));
    }
    response.writeHead(200, { "Content-Type": "application/json" });
    response.end(
      JSON.stringify({
        choices: [
          {
            message: {
              content: `${ASR_STUB_PREFIX} 第 ${asrStubRequests} 次`,
            },
          },
        ],
        usage: { prompt_tokens: 17, completion_tokens: 11 },
      }),
    );
  });
  await new Promise((resolve, reject) => {
    asrStubServer.once("error", reject);
    asrStubServer.listen(0, "127.0.0.1", resolve);
  });
  const address = asrStubServer.address();
  return `http://127.0.0.1:${address.port}/v1`;
}

async function startServices() {
  await mkdir(ARTIFACT_DIR, { recursive: true });
  const asrBaseUrl = await startAsrStub();
  const apiPort = await getFreePort();
  let webPort = await getFreePort();
  while (webPort === apiPort) {
    webPort = await getFreePort();
  }
  API_BASE = `http://127.0.0.1:${apiPort}/api/v1`;
  WEB_BASE = `http://127.0.0.1:${webPort}`;
  const relativeDbPath = `./runtime/e2e-runs/${path.basename(RUN_DIR)}/e2e.db`;
  const databaseUrl = `sqlite+aiosqlite:///${relativeDbPath}`;
  const backendEnv = {
    ...process.env,
    DATABASE_URL: databaseUrl,
    LLM_PROVIDER: "mock",
    LLM_BASE_URL: asrBaseUrl,
    DASHSCOPE_API_KEY: "e2e-local-stub-key",
    CORS_ORIGINS: JSON.stringify([WEB_BASE, `http://localhost:${webPort}`]),
    AUDIO_CHUNK_SECONDS: "2",
    AUDIO_MAX_CHUNKS: "8",
    AUDIO_STORAGE_DIR: `./runtime/e2e-runs/${path.basename(RUN_DIR)}/audio`,
    PYTHONUNBUFFERED: "1",
  };

  const migration = await runCommand({
    command: pythonExecutable,
    args: ["-m", "alembic", "upgrade", "head"],
    cwd: BACKEND_DIR,
    env: backendEnv,
    timeoutMs: 120_000,
  });
  if (migration.code !== 0) {
    throw new Error(
      `Alembic upgrade failed (exit ${migration.code}):\n${migration.stdout}\n${migration.stderr}`,
    );
  }
  console.log("    isolated SQLite migrated to head");

  apiProcess = startManagedProcess({
    name: "backend",
    command: pythonExecutable,
    args: [
      "-m",
      "uvicorn",
      "app.main:app",
      "--host",
      "127.0.0.1",
      "--port",
      String(apiPort),
    ],
    cwd: BACKEND_DIR,
    env: backendEnv,
    logDir: RUN_DIR,
  });
  await waitForHttp(`${API_BASE}/health`, {
    timeoutMs: 30_000,
    label: "FastAPI /health",
  });
  console.log(`    API ready at ${API_BASE}`);

  webProcess = startManagedProcess({
    name: "frontend",
    command: process.execPath,
    args: [
      path.join(FRONTEND_DIR, "node_modules", "next", "dist", "bin", "next"),
      "dev",
      "--hostname",
      "127.0.0.1",
      "--port",
      String(webPort),
    ],
    cwd: FRONTEND_DIR,
    env: {
      ...process.env,
      NEXT_PUBLIC_API_URL: API_BASE,
      NEXT_TELEMETRY_DISABLED: "1",
    },
    logDir: RUN_DIR,
  });
  await waitForHttp(`${WEB_BASE}/`, {
    timeoutMs: 60_000,
    label: "Next.js dev server",
  });
  console.log(`    Web ready at ${WEB_BASE}`);
}

async function waitForUsageSummary(summary, { requireAsr = false } = {}) {
  const successText = `成功 ${summary.success_count} / 失败 ${summary.failed_count}`;
  const tokens = `${summary.input_tokens.toLocaleString("zh-CN")} / ${summary.output_tokens.toLocaleString("zh-CN")}`;
  const cost = Number(summary.estimated_cost).toFixed(6);
  const remaining = Number(summary.remaining_demo_budget).toFixed(6);
  const total = Number(summary.total_demo_budget).toFixed(6);
  await page.waitFor(
    `(() => {
      const section = document.querySelector('section[aria-labelledby="model-usage-summary-heading"]');
      if (!section) return false;
      const text = section.innerText;
      return text.includes(${JSON.stringify(successText)}) &&
        text.includes(${JSON.stringify(`${summary.session_count} 个场次`)}) &&
        text.includes(${JSON.stringify(tokens)}) &&
        text.includes(${JSON.stringify(cost)}) &&
        text.includes(${JSON.stringify(remaining)}) &&
        text.includes(${JSON.stringify(total)}) &&
        text.includes("问题提取") &&
        (${JSON.stringify(requireAsr)} === false || text.includes("语音转写"));
    })()`,
    "home model usage summary to match API",
    20_000,
  );
}

async function setViewport(width, height) {
  await page.send("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: 1,
    mobile: false,
  });
  await page.evaluate(`window.dispatchEvent(new Event("resize")); true`);
  await new Promise((resolve) => setTimeout(resolve, 200));
}

async function assertPageLayout(label) {
  const report = await page.evaluate(`(() => {
    const root = document.documentElement;
    const width = window.innerWidth;
    const scrollWidth = Math.max(root.scrollWidth, document.body.scrollWidth);
    const buttonsWithoutName = [...document.querySelectorAll("button")]
      .filter((button) => {
        const style = getComputedStyle(button);
        if (style.display === "none" || style.visibility === "hidden") return false;
        const labelledBy = button.getAttribute("aria-labelledby");
        const labelledText = labelledBy
          ? labelledBy.split(/\\s+/).map((id) => document.getElementById(id)?.innerText ?? "").join(" ")
          : "";
        return !((button.innerText ?? "").trim() ||
          (button.getAttribute("aria-label") ?? "").trim() ||
          (button.getAttribute("title") ?? "").trim() ||
          labelledText.trim());
      })
      .map((button) => button.outerHTML.slice(0, 240));
    const overflowing = [...document.querySelectorAll("body *")]
      .map((element) => ({ element, rect: element.getBoundingClientRect() }))
      .filter(({ element, rect }) => {
        if (rect.width <= 0 || rect.height <= 0) return false;
        const style = getComputedStyle(element);
        if (style.position === "fixed" || style.visibility === "hidden") return false;
        return rect.right > width + 1 || rect.left < -1;
      })
      .slice(0, 20)
      .map(({ element, rect }) => ({
        tag: element.tagName,
        className: String(element.className).slice(0, 180),
        text: (element.innerText ?? "").replace(/\\s+/g, " ").trim().slice(0, 100),
        left: Math.round(rect.left),
        right: Math.round(rect.right),
        width: Math.round(rect.width),
      }));
    return { width, scrollWidth, buttonsWithoutName, overflowing };
  })()`);
  assert.ok(
    report.scrollWidth <= report.width + 1,
    `${label}: document scrollWidth ${report.scrollWidth} exceeds viewport ${report.width}: ${JSON.stringify(report.overflowing)}`,
  );
  assert.deepEqual(
    report.buttonsWithoutName,
    [],
    `${label}: visible buttons without accessible names`,
  );
  return report;
}

async function dispatchKeyboardKey(key, code, keyCode, text) {
  await page.send("Input.dispatchKeyEvent", {
    type: "rawKeyDown",
    key,
    code,
    text,
    windowsVirtualKeyCode: keyCode,
    nativeVirtualKeyCode: keyCode,
  });
  if (text) {
    await page.send("Input.dispatchKeyEvent", {
      type: "char",
      key,
      code,
      text,
      unmodifiedText: text,
      windowsVirtualKeyCode: keyCode,
      nativeVirtualKeyCode: keyCode,
    });
  }
  await page.send("Input.dispatchKeyEvent", {
    type: "keyUp",
    key,
    code,
    windowsVirtualKeyCode: keyCode,
    nativeVirtualKeyCode: keyCode,
  });
}

async function main() {
  await startServices();
  browser = await launchBrowser({
    userDataDir: path.join(RUN_DIR, "edge-profile"),
    startUrl: `${WEB_BASE}/`,
    extraArgs: [
      "--use-fake-device-for-media-stream",
      "--use-fake-ui-for-media-stream",
      "--autoplay-policy=no-user-gesture-required",
    ],
  });
  page = browser.page;
  await mkdir(DOWNLOAD_DIR, { recursive: true });
  await page.enableDownloads(DOWNLOAD_DIR);
  console.log(`    Edge CDP ready on ${browser.port}`);

  const home = await step("打开首页，确认数据备份区可用", async () => {
    await page.waitForText("最近复盘");
    await page.waitForText("数据备份");
    await page.waitForText("从一次真实问答开始");
    const text = await page.bodyText();
    assert.match(text, /待复习问题/);
    assert.match(text, /最近模型调用失败/);
    return text;
  });
  assert.ok(home.length > 100);

  const sessionId = await step("通过新建复盘表单导入合成问答", async () => {
    await page.navigate(`${WEB_BASE}/sessions/new`);
    await page.waitForText("新建复盘");
    // Wait for Next.js to finish hydrating the client component before typing.
    await new Promise((resolve) => setTimeout(resolve, 800));
    await page.fill("#session-title", API_TITLE);
    await page.fill("#raw-text", RAW_TEXT);
    await waitForButtonEnabled("创建复盘");
    await page.clickText("创建复盘");
    await page.waitFor(
      `location.pathname.startsWith("/sessions/") && location.pathname !== "/sessions/new"`,
      "navigation to the imported session",
      30_000,
    );
    const id = await page.evaluate(`location.pathname.split("/").filter(Boolean).pop()`);
    assert.match(id, /^[0-9a-f-]{36}$/i);
    await page.waitForText("编辑问题卡");
    await page.waitFor(
      `Boolean(document.querySelector('section[aria-label="当前问题卡"]'))`,
      "active question-card section",
    );
    const session = await api(`/sessions/${id}`);
    assert.equal(session.title, API_TITLE);
    assert.ok(session.question_groups.length >= 1);
    await page.screenshot(path.join(ARTIFACT_DIR, "01-session-imported.png"));
    return id;
  });

  const ids = await step("确认导入的问题组/问题并读取稳定 ID", async () => {
    const session = await api(`/sessions/${sessionId}`);
    const group = session.question_groups.find((item) => item.questions.length > 0);
    assert.ok(group, "import should create at least one question");
    return { groupId: group.id, questionId: group.questions[0].id };
  });

  await step("通过页面编辑表单修改组名、文本、类型、方向和严重度", async () => {
    const articleSelector = `article[aria-labelledby="question-group-${ids.groupId}-heading"]`;
    await page.waitFor(
      `Boolean(document.querySelector(${JSON.stringify(articleSelector)}))`,
      "first question-group article",
    );
    await page.clickText("编辑问题卡", { rootSelector: articleSelector });
    await page.waitFor(
      `Boolean(document.querySelector(${JSON.stringify(`#question-text-${ids.questionId}`)}))`,
      "question editing field",
    );
    await page.fill(`#group-title-${ids.groupId}`, EDITED_GROUP_TITLE);
    await page.fill(`#question-text-${ids.questionId}`, EDITED_QUESTION_TEXT);
    await page.fill(`#answer-text-${ids.questionId}`, EDITED_ANSWER_TEXT);
    await page.fill(`#question-type-${ids.questionId}`, "clarification");
    await page.fill(`#question-severity-${ids.questionId}`, "5");
    const checked = await page.evaluate(`(() => {
      const fieldset = document.querySelector(${JSON.stringify(`#question-text-${ids.questionId}`)})?.closest("fieldset");
      if (!fieldset) throw new Error("question fieldset not found");
      const label = [...fieldset.querySelectorAll("label")].find((item) =>
        (item.innerText ?? "").includes("证据核验")
      );
      const input = label?.querySelector('input[type="checkbox"]');
      if (!input) throw new Error("evidence intent checkbox not found");
      if (!input.checked) input.click();
      return input.checked;
    })()`);
    assert.equal(checked, true);
    await page.waitFor(
      `document.querySelector(${JSON.stringify(`#question-severity-${ids.questionId}`)})?.value === "5"`,
      "severity select commit",
    );
    await page.clickText("保存修改", { rootSelector: articleSelector });
    await page.waitForText("问题卡已保存，修改标记已更新。", 20_000);
    const saved = await waitUntil(
      async () => {
        const session = await api(`/sessions/${sessionId}`);
        const group = findGroup(session, ids.groupId);
        const question = findQuestion(session, ids.questionId);
        if (
          group.title === EDITED_GROUP_TITLE &&
          question.question_text === EDITED_QUESTION_TEXT &&
          question.answer.answer_text === EDITED_ANSWER_TEXT &&
          question.question_type === "clarification" &&
          question.severity === 5 &&
          question.intent_codes.includes("evidence") &&
          question.is_user_edited
        ) {
          return { group, question };
        }
        return null;
      },
      { timeoutMs: 20_000, message: "edited question fields to be persisted" },
    );
    assert.equal(saved.question.question_type, "clarification");
    await page.screenshot(path.join(ARTIFACT_DIR, "02-question-edited.png"));
  });

  await step("刷新详情页，确认编辑结果保留", async () => {
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_GROUP_TITLE);
    await page.waitForText("类型：澄清");
    await page.waitForText("严重度 5/5");
    await page.waitForText("已人工修改");
  });

  await step("在复习中心筛选澄清题并标记已掌握", async () => {
    await page.navigate(`${WEB_BASE}/review`);
    await page.waitForText("复习中心");
    await page.waitForText("随机抽一道待复习题");
    await page.waitFor(
      `Boolean(document.querySelector('section[aria-label="复习筛选"]')?.querySelectorAll("select").length >= 2)`,
      "review filters",
    );
    await page.evaluate(`(() => {
      const section = document.querySelector('section[aria-label="复习筛选"]');
      const selects = section.querySelectorAll("select");
      const select = selects[selects.length - 1];
      const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
      setter.call(select, "clarification");
      select.dispatchEvent(new Event("change", { bubbles: true }));
      return select.value;
    })()`);
    await page.waitForText(EDITED_QUESTION_TEXT, 20_000);
    await waitForArticleText(EDITED_QUESTION_TEXT);
    const setRating = await setArticleSelect(EDITED_QUESTION_TEXT, 5);
    assert.equal(setRating, "5");
    // Let the controlled select state settle before submitting the action.
    await new Promise((resolve) => setTimeout(resolve, 150));
    await clickArticleButton(EDITED_QUESTION_TEXT, "标记已掌握");
    await page.waitForText("更新为已掌握", 20_000);
    const history = await waitUntil(
      async () => {
        const entries = await api("/review/history?limit=20");
        return entries.find(
          (entry) =>
            entry.question.id === ids.questionId &&
            entry.question.question_type === "clarification" &&
            entry.result === "completed" &&
            entry.self_rating === 5,
        );
      },
      { timeoutMs: 15_000, message: "completed review history event" },
    );
    assert.equal(history.session.id, sessionId);
    await page.screenshot(path.join(ARTIFACT_DIR, "03-review-completed.png"));
  });

  await step("从复习页进入重答工作区，提交第 1 次重答和三维对比", async () => {
    await page.navigate(`${WEB_BASE}/review/${ids.questionId}`);
    await page.waitForText("重答与对比");
    await page.waitForText("保存这次重答");
    await page.fill("#retry-answer-text", RETRY_ANSWER_TEXT);
    await page.fill("#retry-summary", RETRY_SUMMARY_TEXT);
    await page.clickText("保存这次重答");
    await page.waitForText("已保存第 1 次重答", 20_000);
    await page.waitFor(
      `document.querySelectorAll('input[type="radio"][value="better"]').length >= 3`,
      "three comparison dimensions",
    );
    await page.evaluate(`(() => {
      for (const radio of document.querySelectorAll('input[type="radio"][value="better"]')) {
        radio.click();
      }
      return true;
    })()`);
    await page.clickText("保存我的对比");
    await page.waitForText("已记录对比", 20_000);
    await page.waitForText("已保存第 1 次重答的对比", 20_000);
    await page.screenshot(path.join(ARTIFACT_DIR, "04-retry-compared.png"));
    await page.navigate(`${WEB_BASE}/review/${ids.questionId}`);
    await page.waitForText("已记录对比", 20_000);
  });

  await step("在详情页删除单题并从已删除区恢复", async () => {
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_QUESTION_TEXT);
    await page.clickSelector('button[aria-label="删除主问题"]');
    await page.waitForText("确认删除这道主问题？");
    await page.clickText("确认删除", {
      rootSelector: '[role="group"][aria-label="确认删除问题"]',
    });
    await page.waitFor(
      `document.querySelector('section[aria-label="已删除问题"]') !== null`,
      "deleted questions section",
      20_000,
    );
    await page.clickSelector('button[aria-label="恢复主问题"]');
    const question = await waitUntil(
      async () => {
        const restored = await api(`/sessions/${sessionId}`);
        for (const group of restored.question_groups) {
          const match = group.questions.find((item) => item.id === ids.questionId);
          if (match) return match;
        }
        return null;
      },
      { timeoutMs: 20_000, message: "restored question to reappear in session API" },
    );
    assert.equal(question.deleted_at, null);
  });

  await step("删除场次并确认出现在首页已删除列表", async () => {
    await page.clickText("删除本场");
    await page.waitForText("删除整场复盘？");
    await page.clickText("确认删除本场");
    await page.waitFor(
      `location.pathname === "/" && (document.body?.innerText ?? "").includes("已删除的场次")`,
      "home page deleted-sessions section",
      20_000,
    );
    await page.waitForText(API_TITLE);
    const sessions = await api("/sessions?include_deleted=true");
    const session = sessions.find((item) => item.id === sessionId);
    assert.ok(session);
    assert.ok(session.deleted_at);
    await page.screenshot(path.join(ARTIFACT_DIR, "05-session-deleted.png"));
  });

  await step("从未删除场次处恢复该场并验证详情仍可访问", async () => {
    await page.clickText("恢复场次");
    await page.waitFor(
      `!(document.body?.innerText ?? "").includes("已删除的场次") || !document.body.innerText.includes(${JSON.stringify(API_TITLE)})`,
      "session removed from deleted list",
      20_000,
    );
    const session = await api(`/sessions/${sessionId}?include_deleted=true`);
    assert.equal(session.deleted_at, null);
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_GROUP_TITLE);
    await page.waitForText("删除本场");
  });

  await step("在详情页删除并恢复刚才编辑的问题组", async () => {
    const articleSelector = `article[aria-labelledby="question-group-${ids.groupId}-heading"]`;
    await page.waitForText(EDITED_GROUP_TITLE);
    await page.clickText("删除问题组", { rootSelector: articleSelector });
    await page.waitForText("确认删除这组问题卡？");
    await page.clickText("确认删除", {
      rootSelector: '[role="group"][aria-label="确认删除问题组"]',
    });
    await page.waitFor(
      `Boolean(document.querySelector('section[aria-labelledby="deleted-groups-heading"]'))`,
      "deleted question-groups section",
      20_000,
    );
    await page.waitForText("已删除问题组（1）");
    const deletedSession = await api(`/sessions/${sessionId}?include_deleted=true`);
    const deletedGroup = findGroup(deletedSession, ids.groupId);
    assert.ok(deletedGroup.deleted_at);
    assert.ok(deletedGroup.questions.some((item) => item.id === ids.questionId));

    await page.clickText("恢复问题组");
    const restoredGroup = await waitUntil(
      async () => {
        const restored = await api(`/sessions/${sessionId}?include_deleted=true`);
        const group = findGroup(restored, ids.groupId);
        return group.deleted_at === null ? group : null;
      },
      { timeoutMs: 20_000, message: "question group to reappear as active" },
    );
    assert.ok(restoredGroup.questions.some((item) => item.id === ids.questionId));
    await page.waitFor(
      `document.querySelector('section[aria-labelledby="deleted-groups-heading"]') === null`,
      "deleted question-groups section to disappear",
      20_000,
    );
    await page.waitForText("编辑问题卡");
    await page.screenshot(path.join(ARTIFACT_DIR, "06-question-group-restored.png"));
  });

  let sessionJsonPath;
  await step("实际点击下载单场 JSON 与 Markdown 导出", async () => {
    await page.clickText("导出 JSON 备份");
    sessionJsonPath = await waitForDownloadedFile(
      (name) => name === `session-${sessionId}.json`,
      "single-session JSON download",
    );
    const backup = JSON.parse(await readFile(sessionJsonPath, "utf8"));
    assert.equal(backup.export_version, 2);
    assert.equal(backup.session.id, sessionId);
    assert.equal(backup.session.title, API_TITLE);
    const backupGroup = backup.question_groups.find((group) => group.id === ids.groupId);
    assert.ok(backupGroup);
    assert.equal(backupGroup.title, EDITED_GROUP_TITLE);
    const backupQuestion = backupGroup.questions.find(
      (question) => question.id === ids.questionId,
    );
    assert.ok(backupQuestion);
    assert.equal(backupQuestion.question_type, "clarification");
    assert.equal(backupQuestion.severity, 5);
    assert.equal(backupQuestion.answer.answer_text, EDITED_ANSWER_TEXT);
    assert.ok(backupQuestion.retry_answers.length >= 1);
    assert.ok(backupQuestion.review_events.length >= 1);

    await page.clickText("导出 Markdown");
    const markdownPath = await waitForDownloadedFile(
      (name) => name === `session-${sessionId}.md`,
      "single-session Markdown download",
    );
    const markdown = await readFile(markdownPath, "utf8");
    assert.ok(markdown.includes(EDITED_QUESTION_TEXT));
    assert.ok(markdown.includes(EDITED_ANSWER_TEXT));
    assert.ok(markdown.includes("答辩错题本 · 复盘问题卡导出"));
    await page.screenshot(path.join(ARTIFACT_DIR, "07-exports-downloaded.png"));
  });

  let importedSessionId;
  await step("用下载的单场 JSON 在首页导入为独立新场次", async () => {
    await page.navigate(`${WEB_BASE}/`);
    await page.waitForText("导入单场 JSON 备份");
    const before = await api("/sessions?include_deleted=true");
    await page.setFiles("#session-backup-file", [sessionJsonPath]);
    await page.waitForText("已导入为新场次：", 30_000);
    const href = await page.evaluate(`(() => {
      const link = [...document.querySelectorAll('[role="status"] a')].find((item) =>
        (item.textContent ?? "").includes(${JSON.stringify(API_TITLE)})
      );
      return link?.getAttribute("href") ?? null;
    })()`);
    assert.ok(href, "imported session link should be visible");
    importedSessionId = href.split("/").filter(Boolean).pop();
    assert.notEqual(importedSessionId, sessionId);
    const imported = await api(`/sessions/${importedSessionId}`);
    assert.equal(imported.title, API_TITLE);
    const importedGroup = imported.question_groups.find(
      (group) => group.title === EDITED_GROUP_TITLE,
    );
    assert.ok(importedGroup, "imported copy should retain the edited group title");
    assert.notEqual(importedGroup.id, ids.groupId);
    const importedQuestion = importedGroup.questions.find(
      (question) => question.question_text === EDITED_QUESTION_TEXT,
    );
    assert.ok(importedQuestion, "imported copy should retain the edited question");
    assert.equal(importedQuestion.question_type, "clarification");
    assert.equal(importedQuestion.severity, 5);
    const after = await api("/sessions?include_deleted=true");
    assert.equal(after.length, before.length + 1);
    await page.screenshot(path.join(ARTIFACT_DIR, "08-session-imported.png"));
  });

  let libraryJsonPath;
  let librarySessionCount;
  await step("实际点击下载全库 JSON 备份并核对原场与副本", async () => {
    await page.clickText("导出全库 JSON 备份");
    libraryJsonPath = await waitForDownloadedFile(
      (name) => name.startsWith("interview-reflection-export-") && name.endsWith(".json"),
      "library JSON download",
    );
    const libraryBackup = JSON.parse(await readFile(libraryJsonPath, "utf8"));
    assert.equal(libraryBackup.export_version, 2);
    assert.equal(libraryBackup.includes_deleted_sessions, true);
    const exportedIds = libraryBackup.sessions.map((record) => record.session.id);
    assert.equal(libraryBackup.session_count, exportedIds.length);
    assert.ok(exportedIds.includes(sessionId));
    assert.ok(exportedIds.includes(importedSessionId));
    librarySessionCount = libraryBackup.session_count;
    await page.screenshot(path.join(ARTIFACT_DIR, "09-library-exported.png"));
  });

  await step("用全库 JSON 备份在首页导入新增独立副本", async () => {
    const before = await api("/sessions?include_deleted=true");
    await page.setFiles("#library-backup-file", [libraryJsonPath]);
    await page.waitFor(
      `(() => {
        const text = [...document.querySelectorAll('[role="status"]')]
          .map((item) => item.innerText ?? "")
          .join(" ");
        return text.includes(${JSON.stringify(`已导入 ${librarySessionCount} 个新场次`)}) &&
          text.includes("0 个保留为已删除场次");
      })()`,
      "library import success message",
      30_000,
    );
    const after = await api("/sessions?include_deleted=true");
    const beforeIds = new Set(before.map((item) => item.id));
    const newIds = after.filter((item) => !beforeIds.has(item.id));
    assert.equal(newIds.length, librarySessionCount);
    assert.ok(newIds.every((item) => item.deleted_at === null));
    await page.screenshot(path.join(ARTIFACT_DIR, "10-library-imported.png"));
  });

  await step("在详情页主动发起 AI 诊断，并在首页看到已诊断标签", async () => {
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText("AI 复盘诊断");
    await page.waitForText("未 AI 诊断");
    await new Promise((resolve) => setTimeout(resolve, 600));
    const beforeSession = await api(`/sessions/${sessionId}`);
    const beforeUsage = await api(`/sessions/${sessionId}/usage`);
    const activeQuestions = beforeSession.question_groups.flatMap(
      (group) => group.questions.filter((question) => !question.deleted_at),
    );
    assert.equal(beforeSession.diagnosis, null);
    assert.ok(activeQuestions.length > 0);

    await page.clickText("开始 AI 诊断");
    await page.waitForText("已 AI 诊断", 20_000);
    await page.waitForText("整体判断", 20_000);
    await page.waitForText("逐题诊断", 20_000);

    const diagnosedSession = await api(`/sessions/${sessionId}`);
    assert.ok(diagnosedSession.diagnosis);
    assert.equal(
      diagnosedSession.diagnosis.question_findings.length,
      activeQuestions.length,
    );
    assert.deepEqual(
      new Set(
        diagnosedSession.diagnosis.question_findings.map(
          (finding) => finding.question_id,
        ),
      ),
      new Set(activeQuestions.map((question) => question.id)),
    );
    const afterUsage = await api(`/sessions/${sessionId}/usage`);
    assert.equal(afterUsage.call_count, beforeUsage.call_count + 1);
    assert.equal(afterUsage.success_count, beforeUsage.success_count + 1);
    const diagnosisCall = afterUsage.calls.find(
      (call) => call.task_type === "diagnosis" && call.status === "success",
    );
    assert.ok(diagnosisCall);
    assert.equal(afterUsage.failed_count, beforeUsage.failed_count);
    await page.screenshot(path.join(ARTIFACT_DIR, "11-ai-diagnosis.png"));

    await page.navigate(`${WEB_BASE}/`);
    await page.waitForText("最近复盘");
    await page.waitFor(
      `(() => {
        const link = document.querySelector(${JSON.stringify(`a[href="/sessions/${sessionId}"]`)});
        return Boolean(link?.innerText.includes("已 AI 诊断"));
      })()`,
      "diagnosed label in recent sessions",
      20_000,
    );
    await page.screenshot(path.join(ARTIFACT_DIR, "11-home-diagnosed-label.png"));
  });

  let usageSummaryBefore;
  let sessionUsageBeforeAudio;
  await step("核对首页模型调用总览与 API 数据", async () => {
    await page.waitForText("模型调用总览");
    usageSummaryBefore = await api("/model-usage/summary");
    sessionUsageBeforeAudio = await api(`/sessions/${sessionId}/usage`);
    assert.ok(usageSummaryBefore.call_count >= 1);
    assert.ok(sessionUsageBeforeAudio.call_count >= 1);
    await waitForUsageSummary(usageSummaryBefore);
    await page.screenshot(path.join(ARTIFACT_DIR, "11-home-model-summary.png"));
  });

  const reflectionArticleSelector = `article[aria-labelledby="question-group-${ids.groupId}-heading"]`;
  await step("用浏览器假麦克风录音、stub 转写、编辑保存并刷新验证", async () => {
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText("语音反思");
    await page.waitForText(EDITED_QUESTION_TEXT);
    await clickArticleButton(EDITED_QUESTION_TEXT, "开始录音");
    await page.waitFor(
      `(() => {
        const article = document.querySelector(${JSON.stringify(reflectionArticleSelector)});
        return Boolean(article?.querySelector('section[aria-label="语音反思"]')?.innerText.includes("停止并转写"));
      })()`,
      "active browser recorder",
      10_000,
    );
    await new Promise((resolve) => setTimeout(resolve, 1_200));
    await clickArticleButton(EDITED_QUESTION_TEXT, "停止并转写");
    const recordedTranscript = `${ASR_STUB_PREFIX} 第 1 次`;
    await page.waitFor(
      `(() => {
        const article = document.querySelector(${JSON.stringify(reflectionArticleSelector)});
        return article?.querySelector('section[aria-label="语音反思"] textarea')?.value === ${JSON.stringify(recordedTranscript)};
      })()`,
      "recording transcript from local ASR stub",
      20_000,
    );
    assert.equal(asrStubRequests, 1);

    await markReflectionControls(reflectionArticleSelector);
    await page.fill('[data-e2e-reflection-transcript="1"]', RECORDED_REFLECTION_TEXT);
    await page.fill('[data-e2e-reflection-rating="1"]', "4");
    await page.clickText("保存反思", { rootSelector: reflectionArticleSelector });
    await page.waitForText("反思已保存。", 20_000);
    const savedReflection = await api(`/questions/${ids.questionId}/reflection`);
    assert.equal(savedReflection.transcript, RECORDED_REFLECTION_TEXT);
    assert.equal(savedReflection.self_rating, 4);
    assert.equal(savedReflection.audio_reference, null);

    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_QUESTION_TEXT);
    await page.waitFor(
      `[...document.querySelectorAll('section[aria-label="语音反思"] textarea')].some((field) =>
        field.value === ${JSON.stringify(RECORDED_REFLECTION_TEXT)})`,
      "recording reflection after refresh",
      20_000,
    );
    assert.equal(
      await reflectionTranscriptValue(reflectionArticleSelector),
      RECORDED_REFLECTION_TEXT,
    );
    const usageAfterRecording = await api(`/sessions/${sessionId}/usage`);
    assert.equal(usageAfterRecording.call_count, sessionUsageBeforeAudio.call_count + 1);
    const recordingUsage = usageAfterRecording.calls.find(
      (call) => call.task_type === "asr_transcription" && call.status === "success",
    );
    assert.ok(recordingUsage);
    assert.equal(recordingUsage.input_tokens, 17);
    assert.equal(recordingUsage.output_tokens, 11);
    await page.screenshot(path.join(ARTIFACT_DIR, "12-recording-reflection-saved.png"));
  });

  await step("上传音频文件、stub 转写、编辑保存并刷新验证", async () => {
    const uploadAudioPath = path.join(RUN_DIR, "reflection-upload.webm");
    await writeFile(uploadAudioPath, Buffer.from("E2E synthetic audio bytes; never sent to a real ASR."));
    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_QUESTION_TEXT);
    await page.waitFor(
      `(() => {
        const section = document.querySelector(${JSON.stringify(reflectionArticleSelector)})?.querySelector('section[aria-label="语音反思"]');
        return Boolean(section?.querySelector("textarea") && section?.querySelector('input[type="file"]') && section?.querySelector("select"));
      })()`,
      "reflection controls ready after reload",
      20_000,
    );
    await markReflectionControls(reflectionArticleSelector);
    await page.setFiles('[data-e2e-reflection-audio="1"]', [uploadAudioPath]);
    const uploadedTranscript = `${ASR_STUB_PREFIX} 第 2 次`;
    await page.waitFor(
      `(() => {
        const article = document.querySelector(${JSON.stringify(reflectionArticleSelector)});
        return article?.querySelector('section[aria-label="语音反思"] textarea')?.value === ${JSON.stringify(uploadedTranscript)};
      })()`,
      "upload transcript from local ASR stub",
      20_000,
    );
    assert.equal(asrStubRequests, 2);
    await markReflectionControls(reflectionArticleSelector);
    await page.fill('[data-e2e-reflection-transcript="1"]', UPLOADED_REFLECTION_TEXT);
    await page.clickText("保存修改", { rootSelector: reflectionArticleSelector });
    await page.waitForText("反思已保存。", 20_000);
    const savedReflection = await api(`/questions/${ids.questionId}/reflection`);
    assert.equal(savedReflection.transcript, UPLOADED_REFLECTION_TEXT);
    assert.equal(savedReflection.audio_reference, null);

    await page.navigate(`${WEB_BASE}/sessions/${sessionId}`);
    await page.waitForText(EDITED_QUESTION_TEXT);
    await page.waitFor(
      `[...document.querySelectorAll('section[aria-label="语音反思"] textarea')].some((field) =>
        field.value === ${JSON.stringify(UPLOADED_REFLECTION_TEXT)})`,
      "upload reflection after refresh",
      20_000,
    );
    const usageAfterUpload = await api(`/sessions/${sessionId}/usage`);
    assert.equal(usageAfterUpload.call_count, sessionUsageBeforeAudio.call_count + 2);
    assert.equal(
      usageAfterUpload.calls.filter(
        (call) => call.task_type === "asr_transcription" && call.status === "success",
      ).length,
      2,
    );
    await page.screenshot(path.join(ARTIFACT_DIR, "13-upload-reflection-saved.png"));
  });

  await step("查看单场调用摘要并保存、清除预算阈值", async () => {
    const usage = await api(`/sessions/${sessionId}/usage`);
    assert.equal(usage.call_count, sessionUsageBeforeAudio.call_count + 2);
    await page.waitForText("模型调用与估算");
    await page.waitForText("单场估算预算上限");
    const tokenText = `${usage.input_tokens} / ${usage.output_tokens}`;
    await page.waitFor(
      `(() => {
        const section = document.getElementById("session-usage-heading")?.closest("section");
        const text = section?.innerText ?? "";
        return text.includes(${JSON.stringify(`本场调用 ${usage.call_count} / ${usage.model_call_limit} 次`)}) &&
          text.includes(${JSON.stringify(`成功 ${usage.success_count} · 失败 ${usage.failed_count}`)}) &&
          text.includes(${JSON.stringify(tokenText)}) &&
          text.includes("问题提取") && text.includes("转写记录");
      })()`,
      "session usage panel to match API",
      20_000,
    );
    await page.waitForText("预算：未配置，不计算预算状态");
    await page.fill("#session-budget-input", "0.01");
    await page.clickText("保存预算");
    await page.waitForText("预算上限已保存。");
    const savedBudget = await api(`/sessions/${sessionId}/usage`);
    assert.equal(Number(savedBudget.budget_limit), 0.01);
    assert.equal(savedBudget.budget_exceeded, false);
    await page.waitForText("预算：0.010000（未超出）");
    await page.clickText("清除上限");
    await page.waitForText("预算上限已清除。");
    const clearedBudget = await api(`/sessions/${sessionId}/usage`);
    assert.equal(clearedBudget.budget_limit, null);
    await page.waitForText("预算：未配置，不计算预算状态");
    await page.screenshot(path.join(ARTIFACT_DIR, "14-session-usage-budget.png"));
  });

  await step("首页核对语音转写后的模型调用总览", async () => {
    const summaryAfter = await api("/model-usage/summary");
    assert.equal(summaryAfter.call_count, usageSummaryBefore.call_count + 2);
    assert.equal(summaryAfter.success_count, usageSummaryBefore.success_count + 2);
    assert.equal(summaryAfter.session_count, usageSummaryBefore.session_count);
    assert.equal(summaryAfter.input_tokens, usageSummaryBefore.input_tokens + 34);
    assert.equal(summaryAfter.output_tokens, usageSummaryBefore.output_tokens + 22);
    assert.equal(summaryAfter.estimated_cost, usageSummaryBefore.estimated_cost);
    assert.equal(asrStubRequests, 2);
    await page.navigate(`${WEB_BASE}/`);
    await page.waitForText("模型调用总览");
    await waitForUsageSummary(summaryAfter, { requireAsr: true });
    await page.screenshot(path.join(ARTIFACT_DIR, "15-home-model-summary-after-asr.png"));
  });

  await step("校验单场 JSON 导入的错误状态", async () => {
    const invalidPath = path.join(RUN_DIR, "invalid-session-backup.json");
    await writeFile(invalidPath, "{ not valid JSON");
    await page.setFiles("#session-backup-file", [invalidPath]);
    await page.waitFor(
      `[...document.querySelectorAll('[role="alert"]')].some((item) =>
        (item.innerText ?? "").includes("JSON 解析失败，请选择单场导出的 JSON 文件。"))`,
      "invalid session backup error message",
      20_000,
    );
    await page.screenshot(path.join(ARTIFACT_DIR, "16-invalid-backup-error.png"));
  });

  const experiencePages = [
    ["home", "/", "最近复盘"],
    ["new-session", "/sessions/new", "导入一场答辩或面试"],
    ["session-detail", `/sessions/${sessionId}`, "模型调用与估算"],
    ["review", "/review", "复习中心"],
    ["retry", `/review/${ids.questionId}`, "重答与对比"],
  ];
  for (const [label, width, height, prefix] of [
    ["1600×900", 1600, 900, "17"],
    ["390×844", 390, 844, "18"],
  ]) {
    await step(`${label} 体验验收：五个页面无横向溢出、按钮有可访问名称`, async () => {
      await setViewport(width, height);
      for (const [name, route, marker] of experiencePages) {
        await page.navigate(`${WEB_BASE}${route}`);
        await page.waitForText(marker);
        await new Promise((resolve) => setTimeout(resolve, 250));
        await assertPageLayout(`${label} ${name}`);
        await page.screenshot(path.join(ARTIFACT_DIR, `${prefix}-${label.split("×")[0]}-${name}.png`));
      }
    });
  }

  await step("键盘完成新建复盘核心表单", async () => {
    await setViewport(1440, 1200);
    await page.navigate(`${WEB_BASE}/sessions/new`);
    await page.waitForText("导入一场答辩或面试");
    await new Promise((resolve) => setTimeout(resolve, 800));
    const keyboardTitle = `D051 键盘验收 ${runId}`;
    await page.evaluate(`document.querySelector("#session-title").focus(); true`);
    await page.send("Input.insertText", { text: keyboardTitle });
    await dispatchKeyboardKey("Tab", "Tab", 9);
    assert.equal(await page.evaluate(`document.activeElement?.id ?? ""`), "raw-text");
    await page.send("Input.insertText", { text: RAW_TEXT });
    await waitForButtonEnabled("创建复盘");
    await dispatchKeyboardKey("Tab", "Tab", 9);
    assert.equal(
      await page.evaluate(`(document.activeElement?.innerText ?? "").replace(/\\s+/g, " ").trim()`),
      "创建复盘",
    );
    await dispatchKeyboardKey("Enter", "Enter", 13, "\r");
    await page.waitFor(
      `location.pathname.startsWith("/sessions/") && location.pathname !== "/sessions/new"`,
      "keyboard-created session navigation",
      30_000,
    );
    await page.waitForText("编辑问题卡");
    const keyboardSessionId = await page.evaluate(`location.pathname.split("/").filter(Boolean).pop()`);
    const keyboardSession = await api(`/sessions/${keyboardSessionId}`);
    assert.equal(keyboardSession.title, keyboardTitle);
    await page.screenshot(path.join(ARTIFACT_DIR, "19-keyboard-created-session.png"));
  });

  await step("上传合成音频并离开页面，确认后台转写、时间标注与点击跳段", async () => {
    await setViewport(1440, 1200);
    const audioTitle = `D054 音频后台导入 ${runId}`;
    const audioPath = path.join(RUN_DIR, "d054-synthetic.wav");
    const uploadedWav = createSyntheticWav();
    await writeFile(audioPath, uploadedWav);
    const usageSummaryBeforeAudioImport = await api("/model-usage/summary");
    const asrRequestsBeforeAudioImport = asrStubRequests;

    asrStubDelayMs = 3_000;
    try {
      await page.navigate(`${WEB_BASE}/sessions/new`);
      await page.waitForText("音频导入");
      await page.fill("#audio-session-title", audioTitle);
      await page.setFiles("#audio-file", [audioPath]);
      await waitForButtonEnabled("上传音频并开始转写");
      await page.clickText("上传音频并开始转写");
      await page.waitFor(
        `location.pathname.startsWith("/sessions/") && location.pathname !== "/sessions/new"`,
        "audio session navigation",
        30_000,
      );
      const audioSessionId = await page.evaluate(
        `location.pathname.split("/").filter(Boolean).pop()`,
      );
      const startedSession = await api(`/sessions/${audioSessionId}`);
      assert.equal(startedSession.title, audioTitle);
      assert.ok(["queued", "transcribing"].includes(startedSession.audio.status));
      assert.equal(startedSession.audio.original_filename, "d054-synthetic.wav");
      assert.equal(startedSession.audio.has_file, true);

      await page.waitForText("音频转写");
      await page.waitForText("服务端后台正在转写，离开本页也会继续。", 20_000);
      const progressBeforeLeaving = await page.evaluate(
        `Number(document.querySelector('[role="progressbar"]')?.getAttribute("aria-valuenow") ?? -1)`,
      );
      assert.ok(progressBeforeLeaving >= 0 && progressBeforeLeaving < 100);
      await page.screenshot(path.join(ARTIFACT_DIR, "20-audio-transcribing.png"));

      await page.navigate(`${WEB_BASE}/`);
      const completedSession = await waitUntil(
        async () => {
          const session = await api(`/sessions/${audioSessionId}`);
          return session.audio?.status === "completed" && session.status === "ready"
            ? session
            : null;
        },
        {
          timeoutMs: 45_000,
          message: "background audio transcription to finish after leaving the page",
        },
      );
      assert.equal(asrStubRequests, asrRequestsBeforeAudioImport + 2);
      assert.equal(completedSession.audio.progress_percent, 100);
      assert.equal(completedSession.audio.processed_ms, completedSession.audio.duration_ms);
      assert.equal(completedSession.audio.segments.length, 2);
      assert.ok(
        completedSession.audio.segments.every(
          (segment) =>
            segment.text.includes(ASR_STUB_PREFIX) &&
            segment.start_ms >= 0 &&
            segment.end_ms <= completedSession.audio.duration_ms,
        ),
      );
      assert.ok(completedSession.audio.transcript.includes(ASR_STUB_PREFIX));
      assert.equal(completedSession.question_groups.length, 0);

      const audioUsage = await api(`/sessions/${audioSessionId}/usage`);
      assert.equal(audioUsage.call_count, 2);
      assert.equal(audioUsage.success_count, 2);
      assert.equal(audioUsage.failed_count, 0);
      const usageSummaryAfterAudioImport = await api("/model-usage/summary");
      assert.equal(
        usageSummaryAfterAudioImport.call_count,
        usageSummaryBeforeAudioImport.call_count + 2,
      );
      assert.ok(
        Number(usageSummaryAfterAudioImport.estimated_cost) >
          Number(usageSummaryBeforeAudioImport.estimated_cost),
      );

      const audioResponse = await fetch(
        `${API_BASE}/sessions/${audioSessionId}/audio`,
      );
      assert.equal(audioResponse.status, 200);
      const servedAudio = Buffer.from(await audioResponse.arrayBuffer());
      assert.deepEqual(servedAudio, uploadedWav);

      await page.navigate(`${WEB_BASE}/sessions/${audioSessionId}`);
      await page.waitForText("转写完成", 20_000);
      await page.waitForText("时间标注转写（2 段）", 20_000);
      await page.waitFor(
        `document.querySelectorAll('section[aria-labelledby="session-audio-heading"] ol button').length === 2`,
        "two clickable transcript segments",
        20_000,
      );
      const segmentLabel = await page.evaluate(`(() => {
        const buttons = [...document.querySelectorAll('section[aria-labelledby="session-audio-heading"] ol button')];
        const target = buttons[1];
        target.click();
        return target.getAttribute("aria-label");
      })()`);
      assert.ok(segmentLabel.includes("从 "));
      await page.waitFor(
        `(() => {
          const audio = document.querySelector('audio[aria-label="复盘音频播放器"]');
          return Boolean(audio && audio.currentTime >= 1.5);
        })()`,
        "audio jump to the second segment",
        10_000,
      );
      await page.screenshot(
        path.join(ARTIFACT_DIR, "21-audio-completed-segment-jump.png"),
      );
    } finally {
      asrStubDelayMs = 0;
    }
  });

  await step("编辑转写并做 AI 审核，确认草稿不自动入卡后再应用", async () => {
    const audioSessionId = await page.evaluate(
      `location.pathname.split("/").filter(Boolean).pop()`,
    );
    const usageBeforeReview = await api(`/sessions/${audioSessionId}/usage`);
    assert.equal(usageBeforeReview.call_count, 2);

    await page.fill("#session-audio-review-transcript", AUDIO_REVIEW_TRANSCRIPT);
    await waitForButtonEnabled("开始 AI 审核");
    await page.clickText("开始 AI 审核");
    await page.waitForText("审核通过，等待应用", 30_000);
    await page.waitForText("已生成 2 组 / 2 道问题草稿", 20_000);

    const reviewedSession = await api(`/sessions/${audioSessionId}`);
    assert.equal(reviewedSession.audio.review_is_reasonable, true);
    assert.equal(reviewedSession.audio.review_question_groups.length, 2);
    assert.equal(reviewedSession.audio.review_applied_at, null);
    assert.equal(reviewedSession.question_groups.length, 0);
    const usageAfterReview = await api(`/sessions/${audioSessionId}/usage`);
    assert.equal(usageAfterReview.call_count, usageBeforeReview.call_count + 1);
    assert.ok(
      usageAfterReview.calls.some(
        (call) => call.task_type === "transcript_review" && call.status === "success",
      ),
    );
    await page.waitForText("转写审核", 20_000);
    await page.screenshot(path.join(ARTIFACT_DIR, "22-audio-review-draft.png"));

    await waitForButtonEnabled("应用草稿到问题卡");
    await page.clickText("应用草稿到问题卡");
    await page.waitForText("审核草稿已写入问题卡", 30_000);
    await page.waitForText("为什么先设计接口再拆分数据库迁移？", 20_000);

    const appliedSession = await api(`/sessions/${audioSessionId}`);
    assert.ok(appliedSession.audio.review_applied_at);
    assert.equal(appliedSession.question_groups.length, 2);
    assert.equal(
      appliedSession.question_groups[0].questions[0].answer?.answer_text,
      "我先梳理事务边界，再按表拆分迁移步骤。",
    );
    assert.equal(
      appliedSession.question_groups[1].questions[0].answer?.answer_text,
      "先在测试库执行升级和降级，再核对数据。",
    );
    const appliedExport = await api(`/sessions/${audioSessionId}/export?format=json`);
    assert.equal(appliedExport.transcript_turns.length, 4);
    assert.equal(appliedExport.transcript_turns[0].text, "为什么先设计接口再拆分数据库迁移？");
    await page.screenshot(path.join(ARTIFACT_DIR, "23-audio-review-applied.png"));
  });

  console.log("\n发布加固 E2E PASS: 27 步（核心链路 + AI 诊断 + 语音反思 + 音频后台导入/AI 审核草稿 + 模型用量/预算 + 响应式/键盘/错误/空状态验收）");
  console.log(`Artifacts: ${ARTIFACT_DIR}`);
}

try {
  await main();
} catch (error) {
  if (page) {
    try {
      await page.screenshot(path.join(ARTIFACT_DIR, "failure.png"));
    } catch {
      // Best-effort failure evidence.
    }
    try {
      const text = await page.bodyText();
      await page.evaluate(`document.body?.innerText ?? ""`);
      const fs = await import("node:fs/promises");
      await fs.writeFile(path.join(ARTIFACT_DIR, "failure.txt"), text);
    } catch {
      // Best-effort failure evidence.
    }
  }
  if (apiProcess) {
    console.error(`\n--- backend log tail ---\n${apiProcess.tail().slice(-4_000)}`);
  }
  if (webProcess) {
    console.error(`\n--- frontend log tail ---\n${webProcess.tail().slice(-4_000)}`);
  }
  console.error(`\nE2E failed: ${error.stack ?? error.message}`);
  process.exitCode = 1;
} finally {
  await browser?.close().catch(() => {});
  await webProcess?.stop().catch(() => {});
  await apiProcess?.stop().catch(() => {});
  if (asrStubServer) {
    asrStubServer.closeAllConnections?.();
    await new Promise((resolve) => asrStubServer.close(resolve));
  }
}
