---
type: idea
id: "IDEA-010"
title: "Refund composition — redundant order-number request"
status: inbox
createdAt: "2026-12-26T18:19:08.683Z"
context: "Related: accepted limitation L2 (D129, DEC-2026-0015); docs/hermes/ver-002/17-FINAL-CONSOLIDATION.md §8, same class as L4."
kind: todo
operationId: "hermes-ver-001.refund-redundant-order-number"
todoType: tech-debt
priority: low
source: "VERITAS II Final Consolidation, 2026-12-26"
project: "hermes"
evidence: []
proposal: true
---

## Description

Фраза "To check refund eligibility we need your order number" может появляться рядом с уже названным заказом. Требуется исследовать согласованность запроса дополнительной информации с совокупностью известных авторизованных фактов.

Не считать автоматически, что названный заказ является именно тем заказом, номер которого требуется для следующей проверки.

Классификация: Usability limitation; нарушение обязательных Outcome Integrity guarantees не установлено.

Исправление не реализуется без отдельного решения владельца.
