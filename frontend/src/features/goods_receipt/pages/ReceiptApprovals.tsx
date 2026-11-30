import { Alert, Badge, Button, Group, Paper, Stack, Text, Textarea, Title } from "@mantine/core";
import { useRef, useState } from "react";

import { FormModal } from "../../../shared/ui/FormModal";
import { useCurrentEmployee } from "../../auth/hooks";
import { ApiError, useReviewReceipt, type Receipt } from "../hooks";

const time = (value: string) => new Date(value).toLocaleString("zh-TW", { timeZone: "Asia/Taipei" });
const result = { PENDING: "待審核", APPROVED: "已通過", REJECTED: "已駁回" };

export function ReceiptApprovals({ receipt }: { receipt: Receipt }) {
  const employee = useCurrentEmployee();
  const review = useReviewReceipt();
  const [decision, setDecision] = useState<boolean | null>(null);
  const [target, setTarget] = useState<Receipt["approvals"][number] | null>(null);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const sending = useRef(false);
  const pending = receipt.approvals?.find((approval) => approval.status === "PENDING");
  async function submit() {
    if (!target || decision === null || sending.current) return;
    if (!decision && !reason.trim()) { setError("請填寫駁回原因"); return; }
    sending.current = true; setError(""); setSuccess("");
    try {
      await review.mutateAsync({ id: receipt.id, approvalId: target.id, approve: decision, reason: reason.trim() || undefined });
      setDecision(null); setSuccess(decision ? "審核已通過，庫存已同步更新" : "申請已駁回");
    } catch (failure) {
      const messages = failure instanceof ApiError ? (failure.fields ?? []).map(({ field, message }) => {
        const line = /^items\.(\d+)\./.exec(field);
        return line ? `明細 ${Number(line[1]) + 1}：${message}` : message;
      }) : [];
      setError([failure instanceof Error ? failure.message : "審核未完成", ...messages].join("\n"));
    }
    finally { sending.current = false; }
  }
  if (!receipt.approvals?.length) return null;
  return <Stack>
    {success && <Alert color="green" role="status">{success}</Alert>}
    {pending && <Alert color="orange" title={pending.type === "RECEIPT" ? "待入庫審核" : "待沖銷審核"}>
      <Text>{pending.type === "RECEIPT" ? "單據內容已鎖定，管理者通過後立即入庫。" : "管理者通過後立即沖銷，審核前庫存維持不變。"}</Text>
      {employee.data?.role === "ADMIN" && <Group mt="sm">
        <Button mih={44} onClick={() => { setTarget(pending); setDecision(true); setReason(""); setError(""); }}>審核通過</Button>
        <Button variant="default" mih={44} onClick={() => { setTarget(pending); setDecision(false); setReason(""); setError(""); }}>駁回申請</Button>
      </Group>}
    </Alert>}
    <Paper withBorder p="md" radius="md"><Stack>
      <Title order={2} size="h4">申請與審核歷程</Title>
      {receipt.approvals.map((approval) => <Stack key={approval.id} gap={4} style={{ overflowWrap: "anywhere" }}>
        <Group><Text fw={600}>{approval.type === "RECEIPT" ? "入庫申請" : "沖銷申請"} #{approval.id}</Text><Badge color={approval.status === "REJECTED" ? "red" : approval.status === "PENDING" ? "orange" : "green"}>{result[approval.status]}</Badge></Group>
        <Text size="sm">申請人：{approval.requested_by_name} · {time(approval.requested_at)}</Text>
        {approval.request_reason && <Text size="sm">申請原因：{approval.request_reason}</Text>}
        {approval.reviewed_at && <Text size="sm">審核人：{approval.reviewed_by_name} · {time(approval.reviewed_at)}</Text>}
        {approval.review_reason && <Text size="sm">審核原因：{approval.review_reason}</Text>}
      </Stack>)}
    </Stack></Paper>
    <FormModal opened={decision !== null} title={decision ? "審核通過" : "駁回申請"} onClose={() => setDecision(null)} busy={review.isPending} kind="confirm">
      <Stack><Text>{decision ? `通過 ${receipt.receipt_number} 申請 #${target?.id} 後將立即${target?.type === "RECEIPT" ? "入庫" : "沖銷"}。` : `駁回申請 #${target?.id} 後員工可修改或重新申請，庫存不變。`}</Text>
        <Textarea label={decision ? "審核備註" : "駁回原因"} required={!decision} maxLength={500} value={reason} onChange={(event) => setReason(event.currentTarget.value)} disabled={review.isPending} />
        {error && <Alert color="red" role="alert" style={{ whiteSpace: "pre-line" }}>{error}</Alert>}
        <Group justify="flex-end"><Button variant="default" mih={44} disabled={review.isPending} onClick={() => setDecision(null)}>取消</Button><Button color={decision ? undefined : "red"} mih={44} loading={review.isPending} onClick={() => void submit()}>{decision ? "確認通過" : "確認駁回"}</Button></Group>
      </Stack>
    </FormModal>
  </Stack>;
}
