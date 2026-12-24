import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { mkdir } from "node:fs/promises";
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
const DB_PATH = path.join(RUN_DIR, "e2e.db");
const API_TITLE = `D048 E2E ${runId}`;
const EDITED_GROUP_TITLE = `D048 修订问题组 ${runId}`;
const EDITED_QUESTION_TEXT = `D048 修订问题：为什么没有采用微服务？ ${runId}`;
const EDITED_ANSWER_TEXT = "D048 修订回答：团队小，先保证本地事务一致性。";
const RETRY_ANSWER_TEXT = "D048 重答：我们选择的模块化单体边界清楚，团队可以先把事务与接口约定做稳。";
const RETRY_SUMMARY_TEXT = "D048 重答补充：先说明约束，再给结论。";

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

async function startServices() {
  await mkdir(ARTIFACT_DIR, { recursive: true });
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
    CORS_ORIGINS: JSON.stringify([WEB_BASE, `http://localhost:${webPort}`]),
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

async function main() {
  await startServices();
  browser = await launchBrowser({
    userDataDir: path.join(RUN_DIR, "edge-profile"),
    startUrl: `${WEB_BASE}/`,
  });
  page = browser.page;
  console.log(`    Edge CDP ready on ${browser.port}`);

  const home = await step("打开首页，确认数据备份区可用", async () => {
    await page.waitForText("最近复盘");
    await page.waitForText("数据备份");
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

  console.log("\nD048 E2E PASS: 核心浏览器链路（导入、编辑、复习、重答对比、问题恢复、场次恢复）");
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
  console.error(`\nD048 E2E failed: ${error.stack ?? error.message}`);
  process.exitCode = 1;
} finally {
  await browser?.close().catch(() => {});
  await webProcess?.stop().catch(() => {});
  await apiProcess?.stop().catch(() => {});
}
