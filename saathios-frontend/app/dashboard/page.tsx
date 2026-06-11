"use client";

import { useEffect, useState } from "react";
import { getDashboard } from "@/services/api";
import MetricCard from "@/components/dashboard/MetricCard";
import { DashboardData } from "@/types/dashboard";

export default function DashboardPage() {

  const [data, setData] =
  useState<DashboardData | null>(null);

  useEffect(() => {

    async function load() {

      const result =
        await getDashboard();

      setData(result);

    }

    load();

  }, []);

  if (!data)
    return (
      <div className="p-10">
        Loading Dashboard...
      </div>
    );

  return (
    <div className="min-h-screen bg-sky-50 p-8">

      <h1 className="text-4xl font-bold text-sky-900 mb-2">
        SaathiOS Dashboard
      </h1>

      <p className="text-slate-600 mb-8">
        AI-Native HR Intelligence
      </p>

      <div className="grid grid-cols-4 gap-6">

        <MetricCard
          title="Candidates"
          value={data.candidate_count}
          icon="🎯"
        />

        <MetricCard
          title="Onboarding"
          value={data.onboarding_count}
          icon="🚀"
        />

        <MetricCard
          title="Offboarding"
          value={data.offboarding_count}
          icon="👋"
        />

        <MetricCard
          title="Promotion Ready"
          value={data.promotion_ready}
          icon="📈"
        />

      </div>

    </div>
  );
}