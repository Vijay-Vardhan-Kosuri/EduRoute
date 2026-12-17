import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { financeApi } from "../../api/endpoints";
import { extractErrorMessage } from "../../api/client";
import {
  Button,
  Card,
  LoadingState,
  Modal,
  PageHeader,
  StatusBadge,
} from "../../components/ui";
import { PermissionGate } from "../../permissions/rbac";
import type { Invoice } from "../../types";

export const FinancePage: React.FC = () => {
  const qc = useQueryClient();
  const [payInvoice, setPayInvoice] = useState<Invoice | null>(null);
  const [amount, setAmount] = useState("");
  const [method, setMethod] = useState("upi");
  const [error, setError] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["invoices"],
    queryFn: async () => (await financeApi.listInvoices()).data,
  });

  const payMutation = useMutation({
    mutationFn: () =>
      financeApi.recordPayment({
        invoice: payInvoice!.id,
        amount,
        payment_method: method,
        notes: "Recorded via test payment adapter",
      }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["invoices"] });
      setPayInvoice(null);
      setAmount("");
      setError("");
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  return (
    <div>
      <PageHeader
        title="Transport Fees & Invoices"
        subtitle="Manage invoices, outstanding balances, receipts, and test-mode payments."
      />

      <div className="mb-4 px-3 py-2 bg-amber-50 border border-amber-100 rounded text-xs text-amber-700">
        <strong>Payment Mode:</strong> Payments recorded in this environment are
        clearly flagged as <code>TEST PAYMENT</code>. No raw card details are
        ever stored.
      </div>

      <Card>
        {isLoading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-border text-muted uppercase">
                  <th className="py-2.5 px-2">Invoice #</th>
                  <th className="py-2.5 px-2">Student</th>
                  <th className="py-2.5 px-2">Period</th>
                  <th className="py-2.5 px-2">Total</th>
                  <th className="py-2.5 px-2">Paid</th>
                  <th className="py-2.5 px-2">Balance</th>
                  <th className="py-2.5 px-2">Due Date</th>
                  <th className="py-2.5 px-2">Status</th>
                  <th className="py-2.5 px-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data?.results.map((inv) => (
                  <tr key={inv.id} className="hover:bg-canvas/60">
                    <td className="py-2.5 px-2 font-mono">
                      {inv.invoice_number}
                    </td>
                    <td className="py-2.5 px-2 font-medium text-ink">
                      {inv.student_name}{" "}
                      <span className="text-muted">
                        ({inv.admission_number})
                      </span>
                    </td>
                    <td className="py-2.5 px-2">{inv.period_label}</td>
                    <td className="py-2.5 px-2 tabular-nums">
                      ₹{Number(inv.total_amount).toLocaleString()}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums">
                      ₹{Number(inv.paid_amount).toLocaleString()}
                    </td>
                    <td className="py-2.5 px-2 tabular-nums font-medium">
                      ₹{Number(inv.balance_due).toLocaleString()}
                    </td>
                    <td className="py-2.5 px-2">{inv.due_date}</td>
                    <td className="py-2.5 px-2">
                      <StatusBadge status={inv.status} />
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <PermissionGate permission="finance.manage">
                        {Number(inv.balance_due) > 0 &&
                          inv.status !== "cancelled" && (
                            <Button
                              size="sm"
                              onClick={() => {
                                setPayInvoice(inv);
                                setAmount(String(inv.balance_due));
                              }}
                            >
                              Record Payment
                            </Button>
                          )}
                      </PermissionGate>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal
        open={Boolean(payInvoice)}
        title={`Record Test Payment — ${payInvoice?.invoice_number || ""}`}
        onClose={() => setPayInvoice(null)}
      >
        {error && (
          <div className="mb-3 p-2 bg-red-50 border border-red-200 text-xs text-red-700 rounded">
            {error}
          </div>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            payMutation.mutate();
          }}
          className="space-y-3"
        >
          <div className="text-xs text-muted">
            Student:{" "}
            <strong className="text-ink">{payInvoice?.student_name}</strong> ·
            Balance due: <strong>₹{payInvoice?.balance_due}</strong>
          </div>
          <input
            required
            type="number"
            step="0.01"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-border rounded"
            placeholder="Amount"
          />
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-border rounded"
          >
            <option value="upi">UPI</option>
            <option value="bank_transfer">Bank Transfer</option>
            <option value="cash">Cash</option>
            <option value="cheque">Cheque</option>
            <option value="card_gateway">Card Gateway (Test)</option>
          </select>
          <div className="flex justify-end gap-2 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setPayInvoice(null)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={payMutation.isPending}>
              Confirm Test Payment
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
