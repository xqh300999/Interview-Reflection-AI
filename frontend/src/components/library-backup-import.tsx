"use client";

import { useRouter } from "next/navigation";
import { useRef, useState, type ChangeEvent } from "react";
import { AlertCircle, CheckCircle2, FileUp, LoaderCircle } from "lucide-react";

import { importLibraryBackup } from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

type LibraryImportResult = {
  sessionCount: number;
  deletedSessionCount: number;
};

export function LibraryBackupImport() {
  const router = useRouter();
  const fileInput = useRef<HTMLInputElement>(null);
  const [isImporting, setIsImporting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<LibraryImportResult | null>(null);

  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }

    setError("");
    setResult(null);
    setIsImporting(true);

    try {
      let payload: unknown;
      try {
        payload = JSON.parse(await file.text());
      } catch {
        throw new Error("JSON 解析失败，请选择全库导出的 JSON 文件。");
      }

      const imported = await importLibraryBackup(payload);
      setResult({
        sessionCount: imported.imported_session_count,
        deletedSessionCount: imported.imported_deleted_session_count,
      });
      window.dispatchEvent(new Event(HOME_DATA_CHANGED_EVENT));
      router.refresh();
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "导入全库备份失败，请检查文件后重试。",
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
        htmlFor="library-backup-file"
        className="text-sm font-medium text-slate-800"
      >
        导入全库 JSON 备份
      </label>
      <p className="mt-1 text-xs leading-5 text-slate-500">
        选择“导出全库 JSON 备份”生成的完整文件，一次为其中每个场次创建独立新副本；保留软删除状态、问题子层、反思和复习历史，不覆盖现有数据。文件只在浏览器本地解析，不会保存。
      </p>
      <div className="mt-3 flex items-center gap-2">
        <FileUp className="size-4 shrink-0 text-teal-700" aria-hidden="true" />
        <input
          ref={fileInput}
          id="library-backup-file"
          type="file"
          accept=".json,application/json"
          onChange={handleFileChange}
          disabled={isImporting}
          className="min-w-0 flex-1 text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-teal-700 file:px-3 file:py-2 file:text-xs file:font-medium file:text-white hover:file:bg-teal-800 disabled:cursor-wait disabled:opacity-60"
        />
        {isImporting && (
          <LoaderCircle
            className="size-4 shrink-0 animate-spin text-teal-700"
            aria-label="正在导入全库备份"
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
      {result && (
        <p
          role="status"
          className="mt-3 flex items-start gap-2 rounded-md bg-teal-50 px-3 py-2 text-xs leading-5 text-teal-800"
        >
          <CheckCircle2 className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          <span>
            已导入 {result.sessionCount} 个新场次，其中{" "}
            {result.deletedSessionCount} 个保留为已删除场次。
          </span>
        </p>
      )}
    </div>
  );
}
