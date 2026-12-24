"use client";

import { useState } from "react";

import { ReviewFocus } from "@/components/review-focus";
import { ReviewHistory } from "@/components/review-history";
import { ReviewQueue } from "@/components/review-queue";

export function ReviewWorkspace() {
  const [historyRefreshKey, setHistoryRefreshKey] = useState(0);

  return (
    <div className="space-y-5">
      <ReviewFocus refreshKey={historyRefreshKey} />
      <ReviewQueue
        onReviewed={() => setHistoryRefreshKey((value) => value + 1)}
      />
      <ReviewHistory key={historyRefreshKey} refreshKey={historyRefreshKey} />
    </div>
  );
}
