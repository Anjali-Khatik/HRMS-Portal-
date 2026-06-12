"use client";

import { useEffect, useState } from "react";

import EmployeeCard from "@/components/performance/EmployeeCard";

import {
  getEmployees,
  getPerformanceReview,
} from "@/services/api";

import { Employee } from "@/types/employee";
import { PerformanceReview } from "@/types/performance";

export default function PerformancePage() {

  const [employees, setEmployees] =
    useState<Employee[]>([]);

  const [selectedEmployee,
    setSelectedEmployee] =
      useState<Employee | null>(null);

  const [review, setReview] =
    useState<PerformanceReview | null>(
      null
    );

  const [loading, setLoading] =
    useState(false);

  useEffect(() => {

    async function loadEmployees() {

      try {

        const data =
          await getEmployees();

        setEmployees(data);

      } catch (error) {

        console.error(error);

      }

    }

    loadEmployees();

  }, []);

  useEffect(() => {

    async function loadReview() {

      if (!selectedEmployee)
        return;

      setLoading(true);

      try {

        const data =
          await getPerformanceReview(
            selectedEmployee.name
          );

        setReview(data.review);

      } catch (error) {

        console.error(error);

      } finally {

        setLoading(false);

      }

    }

    loadReview();

  }, [selectedEmployee]);

  return (

    <div className="min-h-screen bg-sky-50 p-8">

      <h1 className="text-4xl font-bold text-sky-900 mb-2">
        📈 Performance Intelligence
      </h1>

      <p className="text-slate-600 mb-8">
        AI-Powered Career Growth Assistant
      </p>

      <div className="grid grid-cols-3 gap-6">

        {/* Employee List */}

        <div>

          <h2 className="font-bold text-xl mb-4 text-sky-900">
            Employees
          </h2>

          <div className="space-y-3">

            {employees.map((employee) => (

              <EmployeeCard
                key={employee.id}
                employee={employee}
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

            ))}

          </div>

        </div>

        {/* AI Review */}

        <div className="col-span-2">

          {!selectedEmployee && (

            <div className="bg-white rounded-2xl shadow-md p-10">

              <h2 className="text-2xl font-bold text-sky-900">
                Select an Employee
              </h2>

              <p className="text-slate-600 mt-3">
                Choose an employee to
                generate AI performance
                insights.
              </p>

            </div>

          )}

          {loading && (

            <div className="bg-white rounded-2xl shadow-md p-10">

              <h2 className="text-xl">
                🤖 Generating AI Review...
              </h2>

            </div>

          )}

          {!loading &&
            selectedEmployee &&
            review && (

            <div className="space-y-6">

              <div className="grid grid-cols-2 gap-6">

                <div className="bg-white rounded-2xl p-6 shadow">

                  <h3 className="font-semibold">
                    Promotion Readiness
                  </h3>

                  <div className="text-4xl font-bold text-green-600 mt-4">
                    {
                      review.promotion_readiness
                    }
                  </div>

                </div>

                <div className="bg-white rounded-2xl p-6 shadow">

                  <h3 className="font-semibold">
                    Review Cycle
                  </h3>

                  <div className="text-3xl font-bold text-sky-700 mt-4">
                    {review.review_cycle}
                  </div>

                </div>

              </div>

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold mb-4">
                  AI Performance Summary
                </h3>

                <p>
                  {review.generated_review}
                </p>

              </div>

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold mb-4">
                  Skill Gap Analysis
                </h3>

                <p>
                  {review.skill_gap_analysis}
                </p>

              </div>

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold mb-4">
                  Goals
                </h3>

                <p>
                  {review.goals}
                </p>

              </div>

              <div className="bg-white rounded-2xl p-6 shadow">

                <h3 className="font-semibold mb-4">
                  Manager Feedback
                </h3>

                <p>
                  {review.feedback}
                </p>

              </div>

            </div>

          )}

        </div>

      </div>

    </div>

  );

}