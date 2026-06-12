"use client";

import { useEffect, useState } from "react";

import { getDashboard } from "@/services/api";

import ModuleCard from "@/components/dashboard/ModuleCard";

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

      {/* Header */}

      <h1 className="text-4xl font-bold text-sky-900 mb-2">
        SaathiOS Dashboard
      </h1>

      <p className="text-slate-600 mb-8">
        AI-Native HR Intelligence Platform
      </p>


      {/* HR Modules */}

      <h2 className="text-2xl font-bold text-slate-800 mb-6">
        HR Intelligence Modules
      </h2>

      <div className="grid grid-cols-2 gap-6">

        <ModuleCard
          icon="🎯"
          title="Recruitment Intelligence"
          description="AI-powered candidate screening, ranking and hiring insights."
          href="/recruitment"
        />

        <ModuleCard
          icon="📈"
          title="Performance Intelligence"
          description="Promotion readiness, growth opportunities and skill analysis."
          href="/performance"
        />

        <ModuleCard
          icon="🚀"
          title="Onboarding Hub"
          description="Track onboarding progress and employee readiness."
          href="/onboarding"
        />

        <ModuleCard
          icon="👋"
          title="Offboarding Hub"
          description="Manage employee exits, asset returns and knowledge transfer."
          href="/offboarding"
        />

      </div>

    </div>

  );
}