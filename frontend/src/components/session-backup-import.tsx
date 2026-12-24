"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState, type ChangeEvent } from "react";
import { AlertCircle, CheckCircle2, FileUp, LoaderCircle } from "lucide-react";

import { importSessionBackup } from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

type ImportedSession = {
  id: string;
  title: string;
};

export function SessionBackupImport() {
  const router = useRouter();
  const fileInput = useRef<HTMLInputElement>(null);
  const [isImporting, setIsImporting] = useState(false);
  const [error, setError] = useState("");
  const [importedSession, setImportedSession] = useState<ImportedSession | null>(
    null,
  );

  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }

    setError("");
    setImportedSession(null);
    setIsImporting(true);

    try {
      let payload: unknown;
      try {
        payload = JSON.parse(await file.text());
      } catch {
        throw new Error("JSON 解析失败，请选择单场导出的 JSON 文件。");
      }

      const session = await importSessionBackup(payload);
      setImportedSession({ id: session.id, title: session.title });
      window.dispatchEvent(new Event(HOME_DATA_CHANGED_EVENT));
      router.refresh();
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "导入单场备份失败，请检查文件后重试。",
      );
    } finally {
      setIsImporting(false);
      if (fileInput.current) {
        fileInput.current.value = "";
      }
    }
  }

  return (
    <div className="mt-4 border-t border-slate-200 pt-4" aria-busy={isImporting}>
      <label
        htmlFor="session-backup-file"
        className="text-sm font-medium text-slate-800"
      >
        导入单场 JSON 备份
      </label>
      <p className="mt-1 text-xs leading-5 text-slate-500">
        选择单场导出的 JSON，在浏览器本地解析后创建一个新场次；不会覆盖原有数据，也不会保存所选文件。
      </p>
      <div className="mt-3 flex items-center gap-2">
        <FileUp className="size-4 shrink-0 text-teal-700" aria-hidden="true" />
        <input
          ref={fileInput}
          id="session-backup-file"
          type="file"
          accept=".json,application/json"
          onChange={handleFileChange}
          disabled={isImporting}
          className="min-w-0 flex-1 text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-teal-700 file:px-3 file:py-2 file:text-xs file:font-medium file:text-white hover:file:bg-teal-800 disabled:cursor-wait disabled:opacity-60"
        />
        {isImporting && (
          <LoaderCircle
            className="size-4 shrink-0 animate-spin text-teal-700"
            aria-label="正在导入备份"
          />
        )}
      </div>
      {error && (
        <p
          role="alert"
          className="mt-3 flex items-start gap-2 rounded-md bg-red-50 px-3 py-2 text-xs leading-5 text-red-700"
        >
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {error}
        </p>
      )}
      {importedSession && (
        <div
          role="status"
          className="mt-3 flex items-start gap-2 rounded-md bg-teal-50 px-3 py-2 text-xs leading-5 text-teal-800"
        >
          <CheckCircle2 className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          <span>
            已导入为新场次：
            <Link
              href={`/sessions/${importedSession.id}`}
              className="font-medium underline underline-offset-2 hover:text-teal-950"
            >
              {importedSession.title}
            </Link>
          </span>
        </div>
      )}
    </div>
  );
}
