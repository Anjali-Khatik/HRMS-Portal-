"use client";

import { useEffect, useState } from "react";

import {
  getOnboardingEmployees,
  getOnboardingByEmployee
} from "@/services/api";

import {
  OnboardingTask
} from "@/types/onboarding";

import {
  OnboardingEmployee
} from "@/types/onboarding";

import EmployeeCard from "@/components/onboarding/EmployeeCard";

export default function OnboardingPage() {

  const [employees, setEmployees] =
    useState<OnboardingEmployee[]>([]);

  const [selectedEmployee,
    setSelectedEmployee] =
      useState<OnboardingEmployee | null>(
        null
      );

  const [tasks, setTasks] =
    useState<OnboardingTask[]>([]);

  const [employeeInfo,
    setEmployeeInfo] =
      useState<{
        name: string;
        designation: string;
      } | null>(null);

  const [loading, setLoading] =
    useState(false);

  useEffect(() => {

    async function loadEmployees() {

      try {

        const data =
          await getOnboardingEmployees();

        setEmployees(data);

        if (data.length > 0) {

          setSelectedEmployee(
            data[0]
          );

        }

      } catch (error) {

        console.error(
          "Failed to load employees",
          error
        );

      }

    }

    loadEmployees();

  }, []);

  useEffect(() => {

    async function loadOnboarding() {

      if (!selectedEmployee)
        return;

      setLoading(true);

      try {

        const data =
          await getOnboardingByEmployee(
            selectedEmployee.id
          );

        setEmployeeInfo(
          data.employee
        );

        setTasks(
          data.tasks || []
        );

      } catch (error) {

        console.error(
          "Failed to load onboarding",
          error
        );

      } finally {

        setLoading(false);

      }

    }

    loadOnboarding();

  }, [selectedEmployee]);

  const completedTasks =
    tasks.filter(
      task =>
        task.status ===
        "COMPLETED"
    );

  const pendingTasks =
    tasks.filter(
      task =>
        task.status ===
          "PENDING" ||
        task.status ===
          "IN_PROGRESS"
    );

  const progress =
    tasks.length > 0
      ? Math.round(
          (
            completedTasks.length /
            tasks.length
          ) * 100
        )
      : 0;

  return (

    <div className="min-h-screen bg-sky-50 p-8">

      <h1 className="text-4xl font-bold text-sky-900 mb-2">
        🚀 Onboarding Hub
      </h1>

      <p className="text-slate-600 mb-8">
        AI Powered Employee Journey
      </p>

      <div className="grid grid-cols-3 gap-6">

        {/* Employee List */}

        <div>

          <h2 className="font-bold text-lg mb-4 text-sky-900">
            New Joiners
          </h2>

          <div className="space-y-3">

            {employees.map(
              (employee) => (

                <EmployeeCard
                  key={
                    employee.id
                  }
                  employee={
                    employee
                  }
                  selected={
                    selectedEmployee?.id ===
                    employee.id
                  }
                  onSelect={() =>
                    setSelectedEmployee(
                      employee
                    )
                  }
                />

              )
            )}

          </div>

        </div>

        {/* Dashboard */}

        <div className="col-span-2 space-y-6">

          {loading && (

            <div className="bg-white rounded-2xl shadow p-8">

              🤖 Loading onboarding insights...

            </div>

          )}

          {!loading &&
            selectedEmployee &&
            employeeInfo && (

            <>

              {/* Metrics */}

              <div className="grid grid-cols-3 gap-4">

                <div className="bg-white rounded-2xl p-6 shadow">

                  <div className="text-slate-500">
                    Progress
                  </div>

                  <div className="text-4xl font-bold text-sky-600 mt-3">

                    {progress}%

                  </div>

                </div>

                <div className="bg-white rounded-2xl p-6 shadow">

                  <div className="text-slate-500">
                    Completed
                  </div>

                  <div className="text-4xl font-bold text-green-600 mt-3">

                    {
                      completedTasks.length
                    }

                  </div>

                </div>

                <div className="bg-white rounded-2xl p-6 shadow">

                  <div className="text-slate-500">
                    Pending
                  </div>

                  <div className="text-4xl font-bold text-orange-500 mt-3">

                    {
                      pendingTasks.length
                    }

                  </div>

                </div>

              </div>

              {/* Progress Bar */}

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold text-lg mb-4">

                  🚀 Onboarding Progress

                </h3>

                <div className="w-full bg-slate-200 h-4 rounded-full">

                  <div
                    className="bg-sky-500 h-4 rounded-full transition-all"
                    style={{
                      width:
                        `${progress}%`
                    }}
                  />

                </div>

                <p className="mt-4 text-slate-600">

                  {
                    completedTasks.length
                  }
                  {" "}
                  of
                  {" "}
                  {tasks.length}
                  {" "}
                  tasks completed

                </p>

              </div>

              {/* AI Recommendation */}

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold text-lg mb-4">

                  🤖 AI Recommendation

                </h3>

                {pendingTasks.length >
                0 ? (

                  <p>

                    Priority action:
                    {" "}
                    <strong>

                      {
                        pendingTasks[0]
                          .task_name
                      }

                    </strong>

                    . Completing this task
                    will improve onboarding
                    readiness and reduce
                    delays.

                  </p>

                ) : (

                  <p className="text-green-700">

                    Employee has completed
                    all onboarding
                    activities and is fully
                    operational.

                  </p>

                )}

              </div>

              {/* Pending Tasks */}

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold text-lg mb-4">

                  ⚠️ Pending Tasks

                </h3>

                <div className="space-y-3">

                  {pendingTasks.map(
                    (task) => (

                      <div
                        key={
                          task.id
                        }
                        className="flex justify-between border-b pb-3"
                      >

                        <span>

                          {
                            task.task_name
                          }

                        </span>

                        <span className="text-orange-500">

                          {
                            task.status
                          }

                        </span>

                      </div>

                    )
                  )}

                </div>

              </div>

              {/* All Tasks */}

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold text-lg mb-4">

                  📋 All Tasks

                </h3>

                <div className="space-y-3">

                  {tasks.map(
                    (task) => (

                      <div
                        key={
                          task.id
                        }
                        className="flex justify-between border-b pb-3"
                      >

                        <div>

                          <div className="font-medium">

                            {
                              task.task_name
                            }

                          </div>

                          <div className="text-sm text-slate-500">

                            {
                              task.category
                            }

                          </div>

                        </div>

                        <div>

                          {task.status ===
                          "COMPLETED"
                            ? "✅"
                            : task.status ===
                              "IN_PROGRESS"
                            ? "⌛"
                            : "⚠️"}

                        </div>

                      </div>

                    )
                  )}

                </div>

              </div>

            </>

          )}

        </div>

      </div>

    </div>

  );

}