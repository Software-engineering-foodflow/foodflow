import { Paper, SimpleGrid, Stack, Table, Text, Title } from "@mantine/core";
import { useMediaQuery } from "@mantine/hooks";

import { CodeTag } from "../../../shared/ui/CodeTag";
import { DataTable } from "../../../shared/ui/DataTable";
import type { Receipt } from "../hooks";
import classes from "./ReceiptDetails.module.css";

export function ReceiptDetails({ receipt }: { receipt: Receipt }) {
  const mobile = useMediaQuery("(max-width: 47.99em)");
  return <Stack style={{ minWidth: 0, overflowWrap: "anywhere" }}>
    <Paper withBorder p="lg" radius="md"><Stack gap="sm">
      <Title order={2} size="h4">進貨資料</Title>
      <SimpleGrid cols={{ base: 1, sm: 2 }}>
        <Text>供應商：{receipt.supplier_name}</Text>
        <Text>進貨日期：{receipt.receipt_date}</Text>
      </SimpleGrid>
    </Stack></Paper>
    <Title order={2} size="h4">進貨明細（{receipt.items.length} 筆）</Title>
    {mobile ? <Stack>{receipt.items.map((item, index) => <Paper key={item.id} component="section" aria-label={`明細 ${index + 1}`} withBorder p="md">
      <Stack gap="sm">
        <Text fw={600}>{index + 1}. {item.ingredient_name}</Text>
        <SimpleGrid cols={2}>
          <Text>數量：{item.quantity ?? "—"} {item.unit}</Text><Text>單價：{item.unit_price ?? "—"}</Text>
          <Text>到期日：{item.expiry_date ?? "—"}</Text><Text>入庫位置：{item.location_name ?? "—"}</Text>
        </SimpleGrid>
        <Text style={{ whiteSpace: "pre-wrap" }}>備註：{item.note ?? "—"}</Text>
        <Text>{item.batch_number ? <CodeTag code={item.batch_number} /> : "—"}</Text>
      </Stack>
    </Paper>)}</Stack> : <div className={classes.table}><DataTable label="進貨明細" minWidth={1050} head={<>
      <Table.Th w={56}>項次</Table.Th><Table.Th w={130}>食材</Table.Th><Table.Th w={110} ta="right">數量</Table.Th>
      <Table.Th w={85} ta="right">單價</Table.Th><Table.Th w={120} ta="center">到期日</Table.Th><Table.Th w={130}>入庫位置</Table.Th>
      <Table.Th w={200}>備註</Table.Th><Table.Th w={180}>來源批次</Table.Th>
    </>}>
      {receipt.items.map((item, index) => <Table.Tr key={item.id} aria-label={`明細 ${index + 1}`}>
        <Table.Td>{index + 1}</Table.Td><Table.Td><Text fw={600}>{item.ingredient_name}</Text></Table.Td>
        <Table.Td ta="right" style={{ whiteSpace: "nowrap" }}><Text component="span" fw={600}>{item.quantity ?? "—"}</Text>{" "}<Text component="span" size="xs" c="dimmed">{item.unit}</Text></Table.Td>
        <Table.Td ta="right">{item.unit_price ?? "—"}</Table.Td>
        <Table.Td ta="center" style={{ whiteSpace: "nowrap" }}>{item.expiry_date ?? "—"}</Table.Td>
        <Table.Td>{item.location_name ?? "—"}</Table.Td>
        <Table.Td style={{ whiteSpace: "pre-wrap" }}>{item.note ?? "—"}</Table.Td>
        <Table.Td>{item.batch_number ? <CodeTag code={item.batch_number} /> : "—"}</Table.Td>
      </Table.Tr>)}
    </DataTable></div>}
  </Stack>;
}
