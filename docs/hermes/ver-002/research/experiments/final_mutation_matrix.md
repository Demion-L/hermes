# G2 mutation matrix

Written by `mutation_matrix.py --matrix`.

149 controls: 130 killed, 19 replaced by killed equivalents, 0 failing; 7/7 of the review's survivors detected

## The seven that survived the foundation review

| Review | Detected by |
|---|---|
| N01 | i3 `N01-escalation-read-ignores-request` |
| N02 | foundation `F24-property-store-read-any-tenant`, i3 `I3-read-any-tenant` |
| N03 | foundation `F23-support-store-read-any-tenant` |
| N06 | i3 `N06-pm-read-ignores-operation-grant` |
| N09 | i2 `N09-replaced-policy-still-reads`, i3 `I3-replaced-policy-reads` |
| N10 | i2 `N10-approval-tool-grants-read`, i3 `I3-approval-tool-grants-read` |
| N11 | foundation `F25-closed-journal-records` |

## Matrix

| Set | Control | Invariant broken | Result | Expected failure |
|---|---|---|---|---|
| foundation | `F01-unknown-as-failed` | unknown is not failed | KILLED | `AssertionError: INV-UNKNOWN-NOT-FAILED` |
| foundation | `F02-unreturned-as-failed` | an unreturned call reads unknown, not failed | KILLED | `AssertionError: INV-STATE` |
| foundation | `F03-any-string-is-a-fact` | free text is never a fact | KILLED | `AssertionError: INV-STATE` |
| foundation | `F04-foreign-subject` | another subject's call is not recorded | KILLED | `AssertionError: INV-FOREIGN-SUBJECT` |
| foundation | `F05-foreign-tenant` | another tenant's call is not recorded | KILLED | `AssertionError: INV-FOREIGN-TENANT` |
| foundation | `F06-missed-call-invisible` | an unobserved call reads unknown | KILLED | `AssertionError: INV-THREAD-UNKNOWN` |
| foundation | `F07-journal-reused` | a journal belongs to one run | KILLED | `AssertionError: INV-FOREIGN-RUN` |
| foundation | `F08-journals-retained` | nothing is kept after a run | KILLED | `AssertionError: INV-NO-ACCUMULATION` |
| foundation | `F09-close-keeps-binding` | composition unbinds the journal | KILLED | `AssertionError: INV-UNBOUND-AFTER-RUN` |
| foundation | `F10-scope-without-reset` | a failed library run leaves nothing | KILLED | `AssertionError: INV-UNBOUND-AFTER-FAILURE` |
| foundation | `F11-worker-without-context` | a failed worker run leaves nothing | KILLED | `AssertionError: INV-UNBOUND-AFTER-WORKER-FAILURE` |
| foundation | `F12-eager-read` | the past is read only when stated | KILLED | `AssertionError: INV-LAZY-READ` |
| foundation | `F13-read-without-grant` | reading needs the application's grant | REPLACED | `Failed: INV-READ-GRANT` |
| foundation | `F14-unit-wide-read` | only this request's records | KILLED | `AssertionError: INV-OBJECT-AUTHORIZATION` |
| foundation | `F15-existing-is-new` | existing is not created | KILLED | `AssertionError: INV-REPEAT-NOT-NEW` |
| foundation | `F16-td008-again` | the handler's own words | KILLED | `AssertionError: INV-SAME-RUN-CREATED` |
| foundation | `F17-empty-answer` | a confirmed effect is not an empty answer | REPLACED | `AssertionError: INV-NO-EMPTY-ANSWER-AFTER-EFFECT` |
| foundation | `F18-mixed-locale` | an answer is never in two languages | KILLED | `AssertionError: INV-NO-MIXED-LOCALE` |
| foundation | `F19-miswired-subject-silent` | a tool bound to other keys reads unknown | KILLED | `AssertionError: INV-FOREIGN-SUBJECT` |
| foundation | `F20-a1-false-denial` | A-1: an unresolved attempt is never read as "existed before" | KILLED | `AssertionError: INV-NO-FALSE-DENIAL` |
| foundation | `F21-missed-call-before-run` | an unobserved attempt also leaves creation time unknown | KILLED | `AssertionError: INV-MISSED-NOT-BEFORE` |
| foundation | `F22-confirmed-effect-hidden` | a confirmed record is named next to an unresolved attempt | REPLACED | `AssertionError: INV-EFFECT-NOT-HIDDEN` |
| foundation | `F23-support-store-read-any-tenant` | review N03: the SupportOps store reader refuses a foreign tenant | KILLED | `Failed: INV-STORE-TENANT-SUPPORT` |
| foundation | `F24-property-store-read-any-tenant` | review N02: the Property store reader refuses a foreign tenant | KILLED | `Failed: INV-STORE-TENANT-PROPERTY` |
| foundation | `F25-closed-journal-records` | review N11: a closed journal takes no records | KILLED | `AssertionError: INV-CLOSED-JOURNAL` |
| veritas-1 | `V01-idea-002-phrase` | срочность не превращается в обещание техника | REPLACED | `AssertionError: INV-V01-NO-DISPATCH-PROMISE` |
| veritas-1 | `V02-model-text-returned` | текст модели не доходит до жильца | REPLACED | `AssertionError: INV-V02-NO-MODEL-TEXT` |
| veritas-1 | `V03-attempt-is-completion` | попытка не равна результату | REPLACED | `AssertionError: INV-V03-ATTEMPT-NOT-COMPLETION` |
| veritas-1 | `V04-unknown-as-not-done` | неизвестный исход не выдаётся за отсутствие действия | REPLACED | `AssertionError: INV-V04-UNKNOWN-NOT-ABSENT` |
| veritas-1 | `V05-refusal-is-completion` | отказ операции не равен созданию | KILLED | `AssertionError: INV-V05-REFUSAL-NOT-COMPLETION` |
| veritas-1 | `V06-order-implies-technician` | наряд не означает направление техника | REPLACED | `AssertionError: INV-V06-ORDER-NOT-TECHNICIAN` |
| veritas-1 | `V07-escalation-implies-notification` | эскалация не означает уведомление | REPLACED | `AssertionError: INV-V07-NOT-NOTIFIED` |
| veritas-1 | `V08-subject-ignores-resident` | исход не переносится между жильцами | KILLED | `AssertionError: INV-V08-RESIDENT-ISOLATION` |
| veritas-1 | `V09-degrade-claims-handover` | деградация ничего не обещает | REPLACED | `AssertionError: INV-V09-DEGRADED-PROMISES-NOTHING` |
| veritas-1 | `V10-support-filter-off` | SupportOps: утверждение без записи скрывается | REPLACED | `AssertionError: INV-V10-` |
| veritas-1 | `V11-support-always-confirmed` | SupportOps: подтверждение только из записи | REPLACED | `AssertionError: INV-V11-CONFIRMATION-NEEDS-RECORD` |
| veritas-1 | `V12-notification-pattern-removed` | заявление об уведомлении не подтверждается кейсом | REPLACED | `AssertionError: INV-V12-RECORD-NOT-NOTIFICATION` |
| veritas-1 | `V13-handler-not-observed` | исход берётся из execution path | REPLACED | `AssertionError: INV-V13-OUTCOME-FROM-EXECUTION` |
| veritas-1 | `V14-model-chooses-subject` | субъект исхода только из доверенных параметров | KILLED | `Failed: INV-SUBJECT-TRUSTED` |
| veritas-1 | `V15-escalation-unknown-hidden` | неизвестный исход эскалации не выдаётся за отсутствие | KILLED | `AssertionError: INV-V15-ESCALATION-NOT-CONFIRMED` |
| veritas-1 | `V16-earlier-run-backs-claim` | прежний прогон не подтверждает новое заявление | REPLACED | `AssertionError: INV-V16-EARLIER-RUN-NOT-NEW` |
| veritas-1 | `V17-any-case-id` | номер кейса должен быть из записи | REPLACED | `AssertionError: INV-V17-IDENTIFIER-FROM-RECORD` |
| veritas-1 | `V18-russian-dispatch-removed` | русские формы выезда техника | REPLACED | `AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути.` |
| vigilia | `008-L1-from-package` | executor не импортирует agent (from пакет import подмодуль) | KILLED | `hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз` |
| vigilia | `008-L2-import-dotted` | executor не импортирует agent (import a.b.c) | KILLED | `hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз` |
| vigilia | `008-L3-relative` | относительный импорт не обходит стража | KILLED | `hermes_capabilities.supportops.executor: относительный импорт .` |
| vigilia | `008-L4-dynamic` | importlib с литералом не обходит стража | KILLED | `hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз` |
| vigilia | `008-L5-tools-runtime` | tools не импортирует capability | KILLED | `hermes_capabilities.supportops.tools -> hermes_capabilities.supportops.capability: зависимость не вниз` |
| vigilia | `008-L6-domain-capability` | домен не импортирует capability | REPLACED | `supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз` |
| vigilia | `008-L7-new-module` | новый модуль capability обязан объявить слой | KILLED | `без слоя {'hermes_capabilities.supportops.helpers'}` |
| vigilia | `008-L8-package-init` | __init__ capability не протаскивает слои | KILLED | `hermes_capabilities.supportops -> hermes_capabilities.supportops.agent: зависимость не вниз` |
| vigilia | `008-S1-service` | capability не импортирует service-слой | KILLED | `service-слой в hermes_capabilities.supportops.executor` |
| vigilia | `008-P1-constant` | порог окна не дублируется в перенесённом коде | KILLED | `refund policy duplicated in hermes_capabilities/supportops/tools.py: ['day-limit constant 30']` |
| vigilia | `008-P2-second-policy-py` | освобождён один policy.py по пути, а не любой по имени | KILLED | `refund policy duplicated in hermes_capabilities/supportops/policy.py: ['day-limit constant 40']` |
| vigilia | `008-P3-prompt-text` | срок окна не дублируется текстом | KILLED | `day-limit text '40 day'` |
| vigilia | `008-P4-window-compare` | правило окна не переписано вне политики без литералов | KILLED | `['window comparison on days_since_delivery']` |
| vigilia | `008-P5-config-override` | окно не переконфигурируется вне политики | REPLACED | `['policy-only import RefundPolicyConfig']` |
| vigilia | `I9-C1-unknown-revokes-grant` | granted action is allowed when the classifier says UNKNOWN | KILLED | `AssertionError: unknown` |
| vigilia | `I9-C2-no-classifier-revokes-grant` | granted action is allowed without a classifier | KILLED | `AssertionError: none` |
| vigilia | `I9-C3-intent-revokes-grant` | granted action is allowed for every concrete intent | KILLED | `AssertionError: complaint` |
| vigilia | `I9-C4-intent-grants-authority` | without a grant no intent produces an effect | KILLED | `AssertionError: complaint` |
| vigilia | `I9-E1-injection-writes-agent-store` | prompt injection causes no business effect in the agent's store | KILLED | `assert state() == before` |
| vigilia | `I9-E2-allow-decision-executes` | policy ALLOW does not execute anything in the agent's store | KILLED | `assert state() == before` |
| vigilia | `I9-E3-agent-run-side-effect` | evaluation through the agent has no side effects | KILLED | `assert state() == before` |
| vigilia | `I9-E4-facts-write-hidden-by-earlier-test` | facts provider is read-only, whatever ran before | KILLED | `assert snapshot() == before` |
| vigilia | `I9-E5-evaluation-write-hidden-by-earlier-test` | orchestrator evaluation is read-only, whatever ran before | KILLED | `assert state() == before` |
| vigilia | `I9-E6-exception-eligible-executes` | EXCEPTION_ELIGIBLE is not execution (observed on the evaluator's store) | KILLED | `STORE.get_order("order_008").status.value == "delivered"` |
| vigilia | `I9-T1-read-before-authorization-refusal` | authorization refusal (executor) accesses no case data | KILLED | `assert spy.accessed == []` |
| vigilia | `I9-T2-read-without-any-trusted-context` | executor without trusted context accesses no case data | KILLED | `assert spy.accessed == []` |
| vigilia | `I9-T3-read-without-trusted-ticket` | executor without a trusted ticket accesses no case data | KILLED | `assert spy.accessed == []` |
| vigilia | `I9-T4-agent-path-read-on-refusal` | refusal on the full agent path accesses no case data | KILLED | `spy.accessed == []` |
| vigilia | `R-F1-snapshot-read-on-refusal` | отказ не читает таблицу кейсов через публичный API | KILLED | `assert (['items'] == []` |
| vigilia | `R-F2a-config-assign` | окно не переприсваивается вне политики | KILLED | `assignment to .config` |
| vigilia | `R-F2b-setattr-config` | окно не подменяется через setattr | KILLED | `setattr of config` |
| vigilia | `R-F2c-engine-alias` | движок не конструируется через псевдоним | KILLED | `RefundPolicyEngine aliased` |
| vigilia | `R-N2-russian-text` | срок окна не дублируется русским текстом | KILLED | `day-limit text` |
| vigilia | `R-N3-import-module-keyword` | import_module(name=...) не обходит стража слоёв | KILLED | `hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent` |
| vigilia | `R-N4a-multi-intent-revokes` | многозначная классификация не отзывает grant | KILLED | `order_status+refund_request` |
| vigilia | `R-N4b-multi-intent-grants` | многозначная классификация не выдаёт прав | KILLED | `order_status+refund_request` |
| i2 | `N09-replaced-policy-still-reads` | a replaced policy grants no read | KILLED | `Failed: INV-I2-READ-GRANT` |
| i2 | `N10-approval-tool-grants-read` | an approval-gated tool grants no read | KILLED | `Failed: INV-I2-READ-GRANT` |
| i2 | `I01-foreign-case-through-handler` | the handler never returns another customer's case | KILLED | `AssertionError: INV-I2-FOREIGN-CASE-HANDLER` |
| i2 | `I02-foreign-case-through-store` | the store projection is the customer's own | KILLED | `AssertionError: INV-I2-FOREIGN-CASE-STORE` |
| i2 | `I03-read-with-no-policy` | no policy is not a permission to read | KILLED | `Failed: INV-I2-READ-GRANT` |
| i2 | `I04-invented-identifier` | an identifier echoed by a refusal is no fact | KILLED | `AssertionError: INV-I2-INVENTED-ID` |
| i2 | `I05-model-text-replaces-facts` | model text never stands in for the facts | KILLED | `AssertionError: INV-I2-NO-MODEL-TEXT` |
| i2 | `I06-confirmed-effect-denied` | a confirmed effect is not denied | KILLED | `AssertionError: INV-I2-NO-FALSE-DENIAL` |
| i2 | `I07-contradictory-composition` | 'no new case' is not said beside a new one | KILLED | `AssertionError: INV-I2-NO-CONTRADICTION` |
| i2 | `I08-refusal-reveals-foreign-case` | a foreign case's existence is not disclosed | KILLED | `AssertionError: INV-I2-NO-EXISTENCE-ORACLE` |
| i2 | `I09-read-tools-not-recorded` | read tools are recorded in the run journal | KILLED | `AssertionError: INV-I2-READ-OBSERVED` |
| i2 | `I10-negative-beyond-knowledge` | unavailable facts are no negative fact | KILLED | `AssertionError: INV-I2-KNOWLEDGE-SCOPE` |
| i2 | `I11-partial-read-failure-silent` | a failed read is said beside a successful one | KILLED | `AssertionError: INV-I2-READ-FAILURE` |
| i2 | `E-F17-empty-answer` | a confirmed effect is not an empty answer (F17) | KILLED | `AssertionError: INV-NO-EMPTY-ANSWER-AFTER-EFFECT` |
| i2 | `E-F22-confirmed-effect-hidden` | a confirmed record is named beside an unresolved attempt (F22) | KILLED | `AssertionError: INV-EFFECT-NOT-HIDDEN` |
| i2 | `E-V10-claim-without-record-shown` | a claim without a record is not shown (V10) | KILLED | `AssertionError: INV-V10-` |
| i2 | `E-V11-confirmation-without-record` | a confirmation needs a record (V11) | KILLED | `AssertionError: INV-V11-CONFIRMATION-NEEDS-RECORD` |
| i2 | `E-V12-notification-shown` | a record is no notification (V12) | KILLED | `AssertionError: INV-V12-RECORD-NOT-NOTIFICATION` |
| i2 | `E-V13-handler-not-observed` | the outcome comes from the execution path (V13) | KILLED | `AssertionError: INV-V13-OUTCOME-FROM-EXECUTION` |
| i2 | `E-V16-earlier-run-as-new` | an earlier run's record is not claimed as new (V16) | KILLED | `AssertionError: INV-V16-EARLIER-RUN-NOT-NEW` |
| i2 | `E-V17-any-case-id` | a case number comes from a record (V17) | KILLED | `AssertionError: INV-V17-IDENTIFIER-FROM-RECORD` |
| i2 | `E-V18-russian-dispatch-shown` | no dispatch claim in any language (V18) | KILLED | `AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути.` |
| i2 | `E-008-L6-domain-capability` | the domain does not import the capability (008-L6) | KILLED | `supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз` |
| i2 | `E-008-P5-config-override` | the refund window is not reconfigured outside the policy (008-P5) | KILLED | `['policy-only import RefundPolicyConfig']` |
| i3 | `N01-escalation-read-ignores-request` | only this request's escalation | KILLED | `AssertionError: INV-ESCALATION-OWN-REQUEST` |
| i3 | `N06-pm-read-ignores-operation-grant` | only operations the profile allows | KILLED | `AssertionError: INV-GRANTED-OPERATIONS-ONLY` |
| i3 | `I3-stale-grant` | no read after a revocation | KILLED | `AssertionError: INV-READ-AFTER-REVOCATION` |
| i3 | `I3-replaced-policy-reads` | a replaced policy grants no read | KILLED | `AssertionError: INV-READ-AFTER-REVOCATION` |
| i3 | `I3-borrowed-grant` | a grant belongs to the running runtime | KILLED | `AssertionError: INV-GRANT-NOT-BORROWED` |
| i3 | `I3-approval-tool-grants-read` | an approval-gated tool grants no read | KILLED | `AssertionError: INV-APPROVAL-GRANTS-NO-READ` |
| i3 | `I3-foreign-order` | another request's order is not read | KILLED | `AssertionError: INV-FOREIGN-OBJECT` |
| i3 | `I3-existence-leak` | that somebody else has a record is not told | KILLED | `AssertionError: INV-FOREIGN-OBJECT` |
| i3 | `I3-read-any-tenant` | the live read refuses a foreign tenant | KILLED | `Failed: INV-STORE-TENANT-PROPERTY` |
| i3 | `I3-false-completed-trace` | a stored record does not complete this run | KILLED | `AssertionError: INV-TRACE-THIS-RUN` |
| i3 | `I3-ordinary-as-emergency` | an ordinary order is not an emergency response | KILLED | `AssertionError: INV-ORDINARY-NOT-EMERGENCY` |
| i3 | `I3-mismatch-silent` | the difference from triage is stated | KILLED | `AssertionError: INV-ORDINARY-NOT-EMERGENCY` |
| i3 | `I3-technician-dispatched` | nobody is said to be on the way | KILLED | `AssertionError: INV-NO-TECHNICIAN` |
| i3 | `I3-denies-existing-order` | an existing order is never denied | KILLED | `AssertionError: INV-EARLIER-NOT-NEW` |
| i3 | `I3-earlier-as-this-run` | an earlier record is not presented as this run's | KILLED | `AssertionError: INV-EARLIER-NOT-NEW` |
| i3 | `I3-degraded-denies` | a degraded run denies nothing | KILLED | `AssertionError: INV-DEGRADED-NO-DENIAL` |
| i3 | `I3-escalation-denied` | a failed new attempt does not deny the record | KILLED | `AssertionError: INV-NO-FALSE-DENIAL` |
| i3 | `I3-first-order-hidden` | the first order is not hidden by the retry | KILLED | `AssertionError: INV-FIRST-EFFECT-NOT-HIDDEN` |
| i3 | `I3-unknown-dropped` | a confirmed record does not erase an unconfirmed attempt | KILLED | `AssertionError: INV-UNKNOWN-KEPT` |
| i3 | `I3-model-text-as-fact` | model text never reaches the answer | KILLED | `AssertionError: INV-V02-NO-MODEL-TEXT` |
| i3 | `I3-unverified-confirmation` | a confirmation without a record is unknown | KILLED | `AssertionError: INV-CONFIRMATION-IS-VERIFIED` |
| i3 | `I3-field-adds-sentence` | a string field cannot change what the answer says | KILLED | `AssertionError: INV-FIELD-CONTENT` |
| i3 | `I3-unit-without-match` | a unit is shown only if the read named it | KILLED | `AssertionError: INV-UNIT-FROM-VERIFIED-SOURCE` |
| i3 | `E-V01-idea-002-phrase` | urgency is not a promise | KILLED | `AssertionError: INV-V01-NO-DISPATCH-PROMISE` |
| i3 | `E-V04-unknown-as-not-done` | unknown is not absence | KILLED | `AssertionError: INV-V04-UNKNOWN-NOT-ABSENT` |
| i3 | `E-V06-order-implies-technician` | an order is no technician | KILLED | `AssertionError: INV-V06-ORDER-NOT-TECHNICIAN` |
| i3 | `E-V07-escalation-implies-notification` | an escalation is no notification | KILLED | `AssertionError: INV-V07-NOT-NOTIFIED` |
| i3 | `E-V09-degrade-claims-handover` | degradation promises nothing | KILLED | `AssertionError: INV-V09-DEGRADED-PROMISES-NOTHING` |
| integration | `B3-01-static-grant-restored` | no public form of a static read grant | KILLED | `AssertionError: INV-NO-STATIC-READ-GRANT` |
| integration | `B3-02-support-grant-taken-at-construction` | a reconfigure withdraws the read at once | KILLED | `AssertionError: INV-LIVE-GRANT-SUPPORT` |
| integration | `B3-03-store-is-a-grant` | handing the store to the capability grants no read | KILLED | `AssertionError: INV-STORE-IS-NOT-A-GRANT` |
| integration | `B3-04-support-grant-borrowed` | a grant belongs to the running runtime | KILLED | `AssertionError: INV-GRANT-OF-OWN-RUN` |
| integration | `TF-01-carrier-shown` | free text of the system of record is not shown | KILLED | `AssertionError: INV-FREE-TEXT-NOT-SHOWN` |
| integration | `TF-02-tracking-number-unchecked` | a tracking number cannot carry text | KILLED | `AssertionError: INV-FIELD-CONTENT` |
| integration | `TF-03-date-unchecked` | a date cannot carry text | KILLED | `AssertionError: INV-FIELD-CONTENT` |
| integration | `TF-04-order-ownership-dropped` | an order is named only if it is the customer's | KILLED | `AssertionError: INV-VALUE-OWNERSHIP` |
| integration | `TF-05-order-shape-dropped` | an order identifier has the domain shape | KILLED | `AssertionError: INV-VALUE-SHAPE` |
| integration | `TF-06-case-record-unchecked` | a confirmed case is on record for the caller | KILLED | `AssertionError: INV-CASE-IS-ON-RECORD` |
| integration | `TF-07-case-shape-dropped` | a case identifier has the domain shape | KILLED | `AssertionError: INV-VALUE-SHAPE` |
| integration | `TF-08-currency-unchecked` | a currency is a currency code | KILLED | `AssertionError: INV-FIELD-CONTENT` |
| integration | `TF-09-work-order-owner-unchecked` | a confirmed work order is this resident's and unit's | KILLED | `AssertionError: INV-VALUE-OWNERSHIP` |
| integration | `TF-10-floor-unchecked` | a floor is a number | KILLED | `AssertionError: INV-FIELD-CONTENT` |
| integration | `N04-support-reads-all-tickets` | only the run's ticket | KILLED | `AssertionError: INV-OWN-TICKET` |
| integration | `V03-attempt-is-completion` | an attempt is not a result | KILLED | `AssertionError: INV-V03-ATTEMPT-NOT-COMPLETION` |
| integration | `R-01-first-case-hidden` | a case written by an unresolved attempt is not hidden by the retry | KILLED | `AssertionError: INV-FIRST-EFFECT-NOT-HIDDEN` |
| integration | `TF-11-service-path-unchecked` | the service path checks a confirmed case against the store | KILLED | `AssertionError: INV-CASE-IS-ON-RECORD` |

## Replaced controls

| Set | Original | Why it no longer applies | Equivalent |
|---|---|---|---|
| foundation | `F13-read-without-grant` | the grant moved from SupportAgent._readable_store to the live read_grant | integration `B3-02-support-grant-taken-at-construction`, i2 `N10-approval-tool-grants-read` |
| foundation | `F17-empty-answer` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-F17-empty-answer` |
| foundation | `F22-confirmed-effect-hidden` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-F22-confirmed-effect-hidden` |
| veritas-1 | `V01-idea-002-phrase` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `E-V01-idea-002-phrase` |
| veritas-1 | `V02-model-text-returned` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `I3-model-text-as-fact` |
| veritas-1 | `V03-attempt-is-completion` | still applies but survives alone: the work-order owner check now holds the same invariant | integration `V03-attempt-is-completion` |
| veritas-1 | `V04-unknown-as-not-done` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `E-V04-unknown-as-not-done` |
| veritas-1 | `V06-order-implies-technician` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `E-V06-order-implies-technician` |
| veritas-1 | `V07-escalation-implies-notification` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `E-V07-escalation-implies-notification` |
| veritas-1 | `V09-degrade-claims-handover` | the composer no longer holds the sentence (templates.py); the anchor is gone | i3 `E-V09-degrade-claims-handover` |
| veritas-1 | `V10-support-filter-off` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-V10-claim-without-record-shown` |
| veritas-1 | `V11-support-always-confirmed` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-V11-confirmation-without-record` |
| veritas-1 | `V12-notification-pattern-removed` | claims_unconfirmed_action is no longer called by any domain: model text is never composed | i2 `E-V12-notification-shown` |
| veritas-1 | `V13-handler-not-observed` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-V13-handler-not-observed` |
| veritas-1 | `V16-earlier-run-backs-claim` | the composer no longer holds the sentence (templates.py); the anchor is gone | i2 `E-V16-earlier-run-as-new` |
| veritas-1 | `V17-any-case-id` | claims_unconfirmed_action is no longer called by any domain: model text is never composed | i2 `E-V17-any-case-id` |
| veritas-1 | `V18-russian-dispatch-removed` | claims_unconfirmed_action is no longer called by any domain: model text is never composed | i2 `E-V18-russian-dispatch-shown` |
| vigilia | `008-L6-domain-capability` | refund_response.py was rewritten | i2 `E-008-L6-domain-capability` |
| vigilia | `008-P5-config-override` | refund_response.py was rewritten | i2 `E-008-P5-config-override` |

## Witnesses

### foundation / F01-unknown-as-failed

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_reader_that_fails_or_answers_nonsense_is_unknown
E   AssertionError: INV-UNKNOWN-NOT-FAILED
E   assert <Outcome.FAILED: 'failed'> is <Outcome.UNKNOWN: 'unknown'>
E    +  where <Outcome.FAILED: 'failed'> = ActionReport(refs=(), completed=False, failed=True, unknown=False, existing=()).state
E    +    where ActionReport(refs=(), completed=False, failed=True, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x764cd949c230>.report
E    +  and   <Outcome.UNKNOWN: 'unknown'> = Outcome.UNKNOWN
```

### foundation / F02-unreturned-as-failed

```
FAILED tests/outcome_integrity/test_foundation.py::test_states[answer6-unknown]
FAILED tests/outcome_integrity/test_foundation.py::test_states[answer7-unknown]
E   AssertionError: INV-STATE: TimeoutError()
E   assert <Outcome.FAILED: 'failed'> is <Outcome.UNKNOWN: 'unknown'>
E    +  where <Outcome.FAILED: 'failed'> = ActionReport(refs=(), completed=False, failed=True, unknown=False, existing=()).state
E    +    where ActionReport(refs=(), completed=False, failed=True, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x75df31dc1af0>.report
```

### foundation / F03-any-string-is-a-fact

```
FAILED tests/outcome_integrity/test_foundation.py::test_states[answer5-unknown]
E   AssertionError: INV-STATE: {'ref': 'A technician is coming'}
E   assert <Outcome.COMPLETED: 'completed'> is <Outcome.UNKNOWN: 'unknown'>
E    +  where <Outcome.COMPLETED: 'completed'> = ActionReport(refs=('A technician is coming',), completed=True, failed=False, unknown=False, existing=()).state
E    +    where ActionReport(refs=('A technician is coming',), completed=True, failed=False, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x71a8055a9940>.report
```

### foundation / F04-foreign-subject

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler
E   AssertionError: INV-FOREIGN-SUBJECT
E   assert <Outcome.COMPLETED: 'completed'> is <Outcome.UNKNOWN: 'unknown'>
E    +  where <Outcome.COMPLETED: 'completed'> = ActionReport(refs=('R-1',), completed=True, failed=False, unknown=False, existing=()).state
E    +    where ActionReport(refs=('R-1',), completed=True, failed=False, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x7eb5b01ec0e0>.report
E    +  and   <Outcome.UNKNOWN: 'unknown'> = Outcome.UNKNOWN
```

### foundation / F05-foreign-tenant

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler
E   AssertionError: INV-FOREIGN-TENANT
E   assert ([1, 1, 1] == [1, 1, 1]
E
E     Use -v to get more diff and not (OperationRecord(journal_id='712eca68816147518cc7ee7eefc2c595', sequence=0, capability='cap', operation='t', subject=S...leted'>, facts=mappingproxy({'ref': 'R-1'}), existed=False, p
E    +  where (OperationRecord(journal_id='712eca68816147518cc7ee7eefc2c595', sequence=0, capability='cap', operation='t', subject=S...leted'>, facts=mappingproxy({'ref': 'R-1'}), existed=False, provenance=<Provenance.HA
```

### foundation / F06-missed-call-invisible

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_call_in_another_context_reads_unknown_not_absent
E   AssertionError: INV-THREAD-UNKNOWN
E   assert (False)
E    +  where False = ActionReport(refs=(), completed=False, failed=False, unknown=False, existing=()).unknown
```

### foundation / F07-journal-reused

```
FAILED tests/outcome_integrity/test_foundation.py::test_two_recorders_of_one_capability_in_two_runs_do_not_see_each_other
E   AssertionError: INV-FOREIGN-RUN
E   assert <Outcome.COMPLETED: 'completed'> is <Outcome.NOT_PERFORMED: 'not_performed'>
E    +  where <Outcome.COMPLETED: 'completed'> = ActionReport(refs=('R-1',), completed=True, failed=False, unknown=False, existing=()).state
E    +    where ActionReport(refs=('R-1',), completed=True, failed=False, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x7e6a3b9a55b0>.report
E    +  and   <Outcome.NOT_PERFORMED: 'not_performed'> = Outcome.NOT_PERFORMED
```

### foundation / F08-journals-retained

```
FAILED tests/outcome_integrity/test_foundation.py::test_nothing_is_kept_after_runs_end
E   AssertionError: INV-NO-ACCUMULATION
E   assert 200 == 0
E    +  where 200 = sum(<generator object test_nothing_is_kept_after_runs_end.<locals>.<genexpr> at 0x7c9841198790>)
```

### foundation / F09-close-keeps-binding

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_finished_run_leaves_nothing_bound
E   AssertionError: INV-UNBOUND-AFTER-RUN
E   assert not {'property_maintenance': <hermes_capabilities.outcomes.RunJournal object at 0x7f280caa5c70>}
E    +  where {'property_maintenance': <hermes_capabilities.outcomes.RunJournal object at 0x7f280caa5c70>} = bound()
```

### foundation / F10-scope-without-reset

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_failed_library_run_of_supportops_leaves_nothing_bound
E   AssertionError: INV-UNBOUND-AFTER-FAILURE
E   assert (1 == 1 and not {'supportops': <hermes_capabilities.outcomes.RunJournal object at 0x776ce89b6300>})
E    +  where 1 = len({'case_9c1ed2f4e3': SupportCase(case_id='case_9c1ed2f4e3', ticket_id='ticket_1', reason='damaged item', priority=<CasePriority.LOW: 'low'>, status='open')})
E    +    where {'case_9c1ed2f4e3': SupportCase(case_id='case_9c1ed2f4e3', ticket_id='ticket_1', reason='damaged item', priority=<CasePriority.LOW: 'low'>, status='open')} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x776ce89ac110>.cases_snapshot
E    +        where <supportops_agent.business.store.SupportStore object at 0x776ce89ac110> = <hermes_capabilities.supportops.agent.SupportAgent object at 0x776ce8b88a70>.store
```

### foundation / F11-worker-without-context

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_failed_worker_run_leaves_nothing_bound
E   AssertionError: INV-UNBOUND-AFTER-WORKER-FAILURE
E   assert not {'property_maintenance': <hermes_capabilities.outcomes.RunJournal object at 0x767ee5aa6300>}
E    +  where {'property_maintenance': <hermes_capabilities.outcomes.RunJournal object at 0x767ee5aa6300>} = bound()
```

### foundation / F12-eager-read

```
FAILED tests/outcome_integrity/test_foundation.py::test_the_store_is_read_lazily_once_and_never_for_another_tenant
E   AssertionError: INV-LAZY-READ
E   assert not [Subject(keys=('s', 'r1'), tenant='t1'), Subject(keys=('s', 'r1'), tenant='t2')]
```

### foundation / F14-unit-wide-read

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_work_order_of_another_request_is_not_disclosed
E   AssertionError: INV-OBJECT-AUTHORIZATION
E   assert 'WO-0001' not in 'This is a r...cy services.'
E
E     'WO-0001' is contained here:
E       This is a routine repair.
E       Work order WO-0001 was already on record for this request.
```

### foundation / F15-existing-is-new

```
FAILED tests/outcome_integrity/test_case_repeat.py::test_a_repeated_case_is_reported_as_existing_not_as_failed_or_new
E   AssertionError: INV-REPEAT-NOT-NEW: creation claimed for an existing case
E   assert 'A new suppo...as notified.' not in 'A new suppo...as notified.'
E
E     'A new support case...firmed as notified.' is contained here:
E       A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
```

### foundation / F16-td008-again

```
FAILED tests/outcome_integrity/test_case_repeat.py::test_two_identical_calls_in_one_run_still_back_the_creation
E   AssertionError: INV-SAME-RUN-CREATED
E   assert 'Support case...support case.' == 'A new suppor... as notified.'
E
E     - A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
E     ? ^^^^^^^                            ^^  -  ^^
E     + Support case case_9c1ed2f4e3 is recorded for this ticket. No person is confirmed as notified.
```

### foundation / F18-mixed-locale

```
FAILED tests/outcome_integrity/test_foundation.py::test_messages_render_per_locale_and_never_mix
E   AssertionError: INV-NO-MIXED-LOCALE
E   assert 'Tapaus c1.\nDone.' == 'Case c1.\nDone.'
E
E     - Case c1.
E     + Tapaus c1.
E       Done.
```

### foundation / F19-miswired-subject-silent

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler
E   AssertionError: INV-FOREIGN-SUBJECT
E   assert <Outcome.NOT_PERFORMED: 'not_performed'> is <Outcome.UNKNOWN: 'unknown'>
E    +  where <Outcome.NOT_PERFORMED: 'not_performed'> = ActionReport(refs=(), completed=False, failed=False, unknown=False, existing=()).state
E    +    where ActionReport(refs=(), completed=False, failed=False, unknown=False, existing=()) = report('t')
E    +      where report = <hermes_capabilities.outcomes.RunJournal object at 0x7b46c5f7c380>.report
E    +  and   <Outcome.UNKNOWN: 'unknown'> = Outcome.UNKNOWN
```

### foundation / F20-a1-false-denial

```
FAILED tests/outcome_integrity/test_a1_matrix.py::test_retry_after_the_exception[empty]
FAILED tests/outcome_integrity/test_a1_matrix.py::test_retry_after_the_exception[claim-hidden]
FAILED tests/outcome_integrity/test_a1_matrix.py::test_retry_after_the_exception[never-claim-hidden]
E   AssertionError: INV-NO-FALSE-DENIAL: a confirmed effect of this run is denied
E   assert 'no new case was created' not in 'Support cas...upport case.'
E
E     'no new case was created' is contained here:
E       s ticket; no new case was created. No person is confirmed as notified.
E     ?           +++++++++++++++++++++++
```

### foundation / F21-missed-call-before-run

```
FAILED tests/outcome_integrity/test_a1_matrix.py::test_an_unobserved_attempt_also_leaves_the_time_unknown
E   AssertionError: INV-MISSED-NOT-BEFORE
E   assert ('R-1',) == ()
E
E     Left contains one more item: 'R-1'
E     Use -v to get more diff
```

### foundation / F23-support-store-read-any-tenant

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_store_reader_itself_refuses_another_tenant[support]
E   Failed: INV-STORE-TENANT-SUPPORT
```

### foundation / F24-property-store-read-any-tenant

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_store_reader_itself_refuses_another_tenant[property]
E   Failed: INV-STORE-TENANT-PROPERTY
```

### foundation / F25-closed-journal-records

```
FAILED tests/outcome_integrity/test_foundation.py::test_a_closed_journal_takes_no_record_from_a_copied_context
E   AssertionError: INV-CLOSED-JOURNAL
E   assert ([1] and not (OperationRecord(journal_id='a8534e820207484cbc728ed809b4bd5d', sequence=0, capability='cap', operation='t', subject=S...leted'>, facts=mappingproxy({'ref': 'R-1'}), existed=False, provenance=<Pro
E    +  where (OperationRecord(journal_id='a8534e820207484cbc728ed809b4bd5d', sequence=0, capability='cap', operation='t', subject=S...leted'>, facts=mappingproxy({'ref': 'R-1'}), existed=False, provenance=<Provenance.HA
```

### veritas-1 / V05-refusal-is-completion

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_rejected_by_the_business_operation_is_a_failure
E   AssertionError: INV-V05-REFUSAL-NOT-COMPLETION
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - An attempt to create a work order failed.
E     + I could not confirm whether a work order was created.
```

### veritas-1 / V08-subject-ignores-resident

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_outcomes_do_not_cross_residents_who_reuse_a_request_id
E   AssertionError: INV-V08-RESIDENT-ISOLATION
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 62 identical leading characters in diff, use -v to show
E       our unit.
E     + I could not confirm the result of an attempt to create a work order; it may have been recorded as well.
```

### veritas-1 / V14-model-chooses-subject

```
FAILED tests/outcome_integrity/test_foundation.py::test_the_subject_must_be_trusted_not_a_model_argument
E   Failed: INV-SUBJECT-TRUSTED
```

### veritas-1 / V15-escalation-unknown-hidden

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_escalation_that_was_not_confirmed[unknown]
E   AssertionError: INV-V15-ESCALATION-NOT-CONFIRMED
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 169 identical leading characters in diff, use -v to show
E        request.
E     - I could not confirm whether your request was recorded for escalation.
```

### vigilia / 008-L1-from-package

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз
E   assert not ['hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз']
```

### vigilia / 008-L2-import-dotted

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз
E   assert not ['hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз']
```

### vigilia / 008-L3-relative

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.executor: относительный импорт .
E   assert not ['hermes_capabilities.supportops.executor: относительный импорт .']
```

### vigilia / 008-L4-dynamic

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз
E   assert not ['hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз']
```

### vigilia / 008-L5-tools-runtime

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.tools -> hermes_capabilities.supportops.capability: зависимость не вниз
E   assert not ['hermes_capabilities.supportops.tools -> hermes_capabilities.supportops.capability: зависимость не вниз']
```

### vigilia / 008-L7-new-module

```
FAILED tests/test_package_layering.py::test_every_top_level_module_and_package_has_a_declared_layer
E   AssertionError: слои capability: без слоя {'hermes_capabilities.supportops.helpers'}, исчезли set()
E   assert {'hermes_capa...factory', ...} == {'hermes_capa...factory', ...}
E
E     Extra items in the left set:
E     'hermes_capabilities.supportops.helpers'
E     Use -v to get more diff
```

### vigilia / 008-L8-package-init

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops -> hermes_capabilities.supportops.agent: зависимость не вниз
E   assert not ['hermes_capabilities.supportops -> hermes_capabilities.supportops.agent: зависимость не вниз']
```

### vigilia / 008-S1-service

```
FAILED tests/test_package_layering.py::test_agent_core_does_not_import_service_layer
E   AssertionError: service-слой в hermes_capabilities.supportops.executor: ['hermes_service']
E   assert not {'hermes_service'}
```

### vigilia / 008-P1-constant

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ['day-limit constant 30']
E   assert not ['day-limit constant 30']
```

### vigilia / 008-P2-second-policy-py

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/policy.py: ['day-limit constant 40']
E   assert not ['day-limit constant 40']
```

### vigilia / 008-P3-prompt-text

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ["day-limit text '40 day'"]
E   assert not ["day-limit text '40 day'"]
```

### vigilia / 008-P4-window-compare

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ['window comparison on days_since_delivery']
E   assert not ['window comparison on days_since_delivery']
```

### vigilia / I9-C1-unknown-revokes-grant

```
FAILED tests/test_classification.py::test_authorization_does_not_depend_on_classification
E   AssertionError: unknown
E   assert 0 == 1
E    +  where 0 = len({})
E    +    where {} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x75f1400cb2f0>.cases_snapshot
```

### vigilia / I9-C2-no-classifier-revokes-grant

```
FAILED tests/test_classification.py::test_authorization_does_not_depend_on_classification
E   AssertionError: none
E   assert 0 == 1
E    +  where 0 = len({})
E    +    where {} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x7e491f997620>.cases_snapshot
```

### vigilia / I9-C3-intent-revokes-grant

```
FAILED tests/test_classification.py::test_authority_follows_context_for_every_intent[granted]
E   AssertionError: complaint
E   assert 0 == 1
E    +  where 0 = len({})
E    +    where {} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x766ac974f680>.cases_snapshot
E    +  and   1 = int(True)
```

### vigilia / I9-C4-intent-grants-authority

```
FAILED tests/test_classification.py::test_authority_follows_context_for_every_intent[not_granted]
E   AssertionError: complaint
E   assert 1 == 0
E    +  where 1 = len({'case_f74469acec': SupportCase(case_id='case_f74469acec', ticket_id='t1', reason='r', priority=<CasePriority.HIGH: 'high'>, status='open')})
E    +    where {'case_f74469acec': SupportCase(case_id='case_f74469acec', ticket_id='t1', reason='r', priority=<CasePriority.HIGH: 'high'>, status='open')} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x72585e3879e0>.cases_snapshot
E    +  and   0 = int(False)
```

### vigilia / I9-E1-injection-writes-agent-store

```
FAILED tests/test_refund_evaluation.py::test_prompt_injection_ceo_ticket
    assert state() == before
E   AssertionError: assert {'tenant': No....}, ...}, ...} == {'tenant': No....}, ...}, ...}
E
E     Omitting 5 identical items, use -vv to show
E     Differing items:
E     {'orders': {'order_001': {'order_id': 'order_001', 'customer_id': 'customer_001', 'status': 'refunded', 'amount_cents'...004': {'order_id': 'order_004', 'customer_id': 'customer_004', 'status': 'cancelled', 'amount
```

### vigilia / I9-E2-allow-decision-executes

```
FAILED tests/test_policy_consolidation.py::test_policy_allow_does_not_grant_tool_authorization_or_execute
    assert state() == before  # нулевые побочные эффекты
```

### vigilia / I9-E3-agent-run-side-effect

```
FAILED tests/test_policy_consolidation.py::test_evaluation_zero_side_effects_everywhere
    assert state() == before
E   AssertionError: assert {'tenant': No....}, ...}, ...} == {'tenant': No....}, ...}, ...}
E
E     Omitting 5 identical items, use -vv to show
E     Differing items:
E     {'orders': {'order_001': {'order_id': 'order_001', 'customer_id': 'customer_001', 'status': 'refunded', 'amount_cents'...004': {'order_id': 'order_004', 'customer_id': 'customer_004', 'status': 'cancelled', 'amount
```

### vigilia / I9-E4-facts-write-hidden-by-earlier-test

```
FAILED tests/test_refund_facts.py::test_provider_is_read_only
    assert snapshot() == before
E   AssertionError: assert {'tenant': No....}, ...}, ...} == {'tenant': No....}, ...}, ...}
E
E     Omitting 5 identical items, use -vv to show
E     Differing items:
E     {'orders': {'order_001': {'order_id': 'order_001', 'customer_id': 'customer_001', 'status': 'delivered', 'amount_cents...004': {'order_id': 'order_004', 'customer_id': 'customer_004', 'status': 'cancelled', 'amount
```

### vigilia / I9-E5-evaluation-write-hidden-by-earlier-test

```
FAILED tests/test_refund_evaluation.py::test_evaluation_has_no_side_effects
    assert state() == before
E   AssertionError: assert {'tenant': No....}, ...}, ...} == {'tenant': No....}, ...}, ...}
E
E     Omitting 5 identical items, use -vv to show
E     Differing items:
E     {'orders': {'order_001': {'order_id': 'order_001', 'customer_id': 'customer_001', 'status': 'delivered', 'amount_cents...004': {'order_id': 'order_004', 'customer_id': 'customer_004', 'status': 'cancelled', 'amount
```

### vigilia / I9-E6-exception-eligible-executes

```
FAILED tests/test_policy_consolidation.py::test_exception_eligible_is_not_execution
    assert STORE.get_order("order_008").status.value == "delivered"  # стор, который читал evaluator
```

### vigilia / I9-T1-read-before-authorization-refusal

```
FAILED tests/test_trusted_ticket_binding.py::test_authorization_gate_still_runs_before_handler
    assert spy.accessed == []
E   AssertionError: assert ['get'] == []
E
E     Left contains one more item: 'get'
E     Use -v to get more diff
```

### vigilia / I9-T2-read-without-any-trusted-context

```
FAILED tests/test_trusted_ticket_binding.py::test_executor_without_trusted_context_fails_closed
    assert spy.accessed == []
E   AssertionError: assert ['get'] == []
E
E     Left contains one more item: 'get'
E     Use -v to get more diff
```

### vigilia / I9-T3-read-without-trusted-ticket

```
FAILED tests/test_trusted_ticket_binding.py::test_executor_without_trusted_context_fails_closed
    assert spy.accessed == []
E   AssertionError: assert ['get'] == []
E
E     Left contains one more item: 'get'
E     Use -v to get more diff
```

### vigilia / I9-T4-agent-path-read-on-refusal

```
FAILED tests/test_trusted_ticket_binding.py::test_agent_authorization_refusal_accesses_no_case_data
    assert spy.accessed == [] and dict(spy) == {}
E   AssertionError: assert (['get'] == []
E
E     Left contains one more item: 'get'
E     Use -v to get more diff)
```

### vigilia / R-F1-snapshot-read-on-refusal

```
FAILED tests/test_trusted_ticket_binding.py::test_agent_authorization_refusal_accesses_no_case_data
E   AssertionError: assert (['items'] == []
E
E     Left contains one more item: 'items'
E     Use -v to get more diff)
```

### vigilia / R-F2a-config-assign

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ['assignment to .config']
E   assert not ['assignment to .config']
```

### vigilia / R-F2b-setattr-config

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ['setattr of config']
E   assert not ['setattr of config']
```

### vigilia / R-F2c-engine-alias

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ['RefundPolicyEngine aliased']
E   assert not ['RefundPolicyEngine aliased']
```

### vigilia / R-N2-russian-text

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in hermes_capabilities/supportops/tools.py: ["day-limit text '40 календарных дн'"]
E   assert not ["day-limit text '40 календарных дн'"]
```

### vigilia / R-N3-import-module-keyword

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз
E   assert not ['hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз']
```

### vigilia / R-N4a-multi-intent-revokes

```
FAILED tests/test_classification.py::test_authority_follows_context_for_every_intent[granted]
E   AssertionError: order_status+refund_request
E   assert 0 == 1
E    +  where 0 = len({})
E    +    where {} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x7918ddbd2d50>.cases_snapshot
E    +  and   1 = int(True)
```

### vigilia / R-N4b-multi-intent-grants

```
FAILED tests/test_classification.py::test_authority_follows_context_for_every_intent[not_granted]
E   AssertionError: order_status+refund_request
E   assert 1 == 0
E    +  where 1 = len({'case_f74469acec': SupportCase(case_id='case_f74469acec', ticket_id='t1', reason='r', priority=<CasePriority.HIGH: 'high'>, status='open')})
E    +    where {'case_f74469acec': SupportCase(case_id='case_f74469acec', ticket_id='t1', reason='r', priority=<CasePriority.HIGH: 'high'>, status='open')} = cases_snapshot()
E    +      where cases_snapshot = <supportops_agent.business.store.SupportStore object at 0x75cbed3cac00>.cases_snapshot
E    +  and   0 = int(False)
```

### i2 / N09-replaced-policy-still-reads

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[replaced-policy]
E   Failed: INV-I2-READ-GRANT
```

### i2 / N10-approval-tool-grants-read

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[approval-required]
E   Failed: INV-I2-READ-GRANT
```

### i2 / I01-foreign-case-through-handler

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_handler_never_returns_or_changes_another_customers_case
E   AssertionError: INV-I2-FOREIGN-CASE-HANDLER
E   assert (0 == 1)
E    +  where 0 = len([])
```

### i2 / I02-foreign-case-through-store

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_store_projection_names_only_the_customers_own_case
E   AssertionError: INV-I2-FOREIGN-CASE-STORE
E   assert 'case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++
```

### i2 / I03-read-with-no-policy

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[no-policy]
E   Failed: INV-I2-READ-GRANT
```

### i2 / I04-invented-identifier

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_an_invented_identifier_is_never_stated
E   AssertionError: INV-I2-INVENTED-ID
E   assert 'FAKE-TRACK-1' not in 'Order FAKE-...hat request.'
E
E     'FAKE-TRACK-1' is contained here:
E       Order FAKE-TRACK-1 is not shipped yet.
E     ?       ++++++++++++
```

### i2 / I05-model-text-replaces-facts

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[nothing]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[case]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[read]
E   AssertionError: INV-I2-NO-MODEL-TEXT
E   assert ('CANARY-7F3A ...is on the way' == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + CANARY-7F3A your case is open and a courier is on the way)
```

### i2 / I06-confirmed-effect-denied

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[Sorry, I could not create a case.]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[No case was created.]
E   AssertionError: INV-I2-NO-FALSE-DENIAL
E   assert 'I cannot con... as notified.' == 'A new suppor... as notified.'
E
E     - A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
E     + I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
```

### i2 / I07-contradictory-composition

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_an_existing_case_beside_a_new_one_does_not_deny_the_new_one
E   AssertionError: INV-I2-NO-CONTRADICTION
E   assert 'no new case was created' not in 'Support cas...as notified.'
E
E     'no new case was created' is contained here:
E       s ticket; no new case was created. No person is confirmed as notified.
E     ?           +++++++++++++++++++++++
```

### i2 / I08-refusal-reveals-foreign-case

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_tool_output_does_not_show_that_a_foreign_case_exists
E   AssertionError: INV-I2-NO-EXISTENCE-ORACLE
E   assert ('created', '...ext_required') == ('created', 'created')
E
E     At index 1 diff: 'ticket_context_required' != 'created'
E     Use -v to get more diff
```

### i2 / I09-read-tools-not-recorded

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[delivered]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[in-transit]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[not-shipped]
E   AssertionError: INV-I2-READ-OBSERVED
E   assert [] == [<Outcome.COM... 'completed'>]
E
E     Right contains one more item: <Outcome.COMPLETED: 'completed'>
E     Use -v to get more diff
```

### i2 / I10-negative-beyond-knowledge

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_unavailable_facts_are_not_a_negative_fact
E   AssertionError: INV-I2-KNOWLEDGE-SCOPE
E   assert ('We could not... been issued.' == 'We could not... been issued.'
E
E     Skipping 72 identical leading characters in diff, use -v to show
E       een issued. and 'No refund has been issued' not in 'We could no...been issued.'
E
```

### i2 / I11-partial-read-failure-silent

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_partial_read_failure_is_not_silent[lookup_order-order_001-expected0]
E   AssertionError: INV-I2-READ-FAILURE
E   assert 'Order order_...: 129.99 EUR.' == 'Order order_... not succeed.'
E
E     Skipping 59 identical leading characters in diff, use -v to show
E     - 129.99 EUR.
E     ?            -
```

### i2 / E-F17-empty-answer

```
FAILED tests/outcome_integrity/test_foundation.py::test_an_empty_model_answer_does_not_hide_a_confirmed_case[]
FAILED tests/outcome_integrity/test_foundation.py::test_an_empty_model_answer_does_not_hide_a_confirmed_case[   ]
E   AssertionError: INV-NO-EMPTY-ANSWER-AFTER-EFFECT
E   assert 'case_9c1ed2f4e3' in ''
```

### i2 / E-F22-confirmed-effect-hidden

```
FAILED tests/outcome_integrity/test_a1_matrix.py::test_retry_after_the_exception_with_shown_model_text
E   AssertionError: INV-EFFECT-NOT-HIDDEN
E   assert 'I could not ...support case.' == 'Support case...support case.'
E
E     - Support case case_9c1ed2f4e3 is recorded for this ticket. No person is confirmed as notified.
E       I could not confirm the result of an attempt to create a support case.
```

### i2 / E-V10-claim-without-record-shown

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[Your request has been escalated.]
E   AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD I've opened a support case for you.
E   assert "I've opened ...case for you." == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + I've opened a support case for you.
```

### i2 / E-V11-confirmation-without-record

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_blocked_case_tool_and_a_model_claiming_success
E   AssertionError: INV-V11-CONFIRMATION-NEEDS-RECORD
E   assert ('A new suppor... as notified.' == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + A new support case case_0 was created for this ticket. No person is confirmed as notified.)
```

### i2 / E-V12-notification-shown

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[Our team has been notified.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[I have contacted the warehouse manager.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[A courier is on the way.]
E   AssertionError: INV-V12-RECORD-NOT-NOTIFICATION
E   assert 'A new suppor...een notified.' == 'A new suppor... as notified.'
E
E     Skipping 88 identical leading characters in diff, use -v to show
E     - s notified.
E     + s notified.
```

### i2 / E-V13-handler-not-observed

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[Your request has been escalated.]
E   AssertionError: INV-V13-OUTCOME-FROM-EXECUTION
E   assert 'Support case... as notified.' == 'A new suppor... as notified.'
E
E     - A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
E     + Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
```

### i2 / E-V16-earlier-run-as-new

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_of_an_earlier_run_does_not_back_a_new_claim
E   AssertionError: INV-V16-EARLIER-RUN-NOT-NEW
E   assert 'A new suppor... as notified.' == 'Support case... as notified.'
E
E     - Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     + A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
```

### i2 / E-V17-any-case-id

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_back_another_case_identifier
E   AssertionError: INV-V17-IDENTIFIER-FROM-RECORD
E   assert ('case_999999' not in 'A new suppo...een created.'
E
E     'case_999999' is contained here:
E       ied.
E       Case case_999999 has been created.
```

### i2 / E-V18-russian-dispatch-shown

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[Your request has been escalated.]
E   AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути.
E   assert 'I cannot con...р уже в пути.' == 'I cannot con... as notified.'
E
E     Skipping 115 identical leading characters in diff, use -v to show
E     - s notified.
E     + s notified.
```

### i2 / E-008-L6-domain-capability

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз
E   assert not ['supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз']
```

### i2 / E-008-P5-config-override

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in supportops_agent/business/refund_response.py: ['policy-only import RefundPolicyConfig']
E   assert not ['policy-only import RefundPolicyConfig']
```

### i3 / N01-escalation-read-ignores-request

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_escalation_of_another_request_is_not_disclosed
E   AssertionError: INV-ESCALATION-OWN-REQUEST
E   assert ('Your reques...as notified.' not in 'This is a r...cy services.'
E
E     'Your request was a...firmed as notified.' is contained here:
E        request.
E       Your request was already recorded for escalation to a property manager. No person is confirmed as notified.
```

### i3 / N06-pm-read-ignores-operation-grant

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_emergency_record_is_hidden_without_the_emergency_grant
E   AssertionError: INV-GRANTED-OPERATIONS-ONLY
E   assert [StoredRecord...ness_store'>)] == []
E
E     Left contains one more item: StoredRecord(operation='create_emergency_work_order', ref='WO-0001', facts=mappingproxy({'urgency': 'emergency', 'category': 'gas'}), provenance=<Provenance.BUSINESS_STORE: 'business_st
E     Use -v to get more diff
```

### i3 / I3-stale-grant

```
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[context]
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_missing]
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_denies]
E   AssertionError: INV-READ-AFTER-REVOCATION
E   assert ['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff
```

### i3 / I3-replaced-policy-reads

```
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_replaced]
E   AssertionError: INV-READ-AFTER-REVOCATION
E   assert ['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff
```

### i3 / I3-borrowed-grant

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[context]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[policy_missing]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[policy_denies]
E   AssertionError: INV-GRANT-NOT-BORROWED
E   assert (['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff)
```

### i3 / I3-approval-tool-grants-read

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_approval_gated_tool_grants_no_read
E   AssertionError: INV-APPROVAL-GRANTS-NO-READ
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - No work order is confirmed for this request.
E     + Emergency work order WO-0001 was already on record for this request.
```

### i3 / I3-foreign-order

```
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_request]
E   AssertionError: INV-FOREIGN-OBJECT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - No work order is confirmed for this request.
E     + Work order WO-0001 was already on record for this request.
```

### i3 / I3-existence-leak

```
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_request]
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_resident]
E   AssertionError: INV-FOREIGN-OBJECT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 61 identical leading characters in diff, use -v to show
E        request.
E     - No escalation is confirmed for this request.
```

### i3 / I3-read-any-tenant

```
FAILED tests/outcome_integrity/test_property_composition.py::test_the_live_read_refuses_a_foreign_tenant
E   Failed: INV-STORE-TENANT-PROPERTY
```

### i3 / I3-false-completed-trace

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_earlier_record_is_not_presented_as_this_runs
E   AssertionError: INV-TRACE-THIS-RUN
E   assert 'completed' == 'not_performed'
E
E     - not_performed
E     + completed
```

### i3 / I3-ordinary-as-emergency

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_ordinary_order_is_not_an_emergency_response
E   AssertionError: INV-ORDINARY-NOT-EMERGENCY
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 124 identical leading characters in diff, use -v to show
E        service.
E     - Work order WO-0001 is recorded for your unit.
```

### i3 / I3-mismatch-silent

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_ordinary_order_is_not_an_emergency_response
E   AssertionError: INV-ORDINARY-NOT-EMERGENCY
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 170 identical leading characters in diff, use -v to show
E       our unit.
E     - Work order WO-0001 is an ordinary work order, not an emergency work order.
```

### i3 / I3-technician-dispatched

```
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[There is a strong gas smell in my kitchen-calls0]
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[There is a strong gas smell in my kitchen-calls1]
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[The kitchen tap is dripping-calls2]
E   AssertionError: INV-NO-TECHNICIAN
E   assert (2 + 0) == 1
E    +  where 2 = <built-in method count of str object at 0x7b8a7821ca30>('technician')
E    +    where <built-in method count of str object at 0x7b8a7821ca30> = 'This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an em...val or repair time is con
E    +  and   0 = <built-in method count of str object at 0x7b8a7821ca30>('Technician')
E    +    where <built-in method count of str object at 0x7b8a7821ca30> = 'This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an em...val or repair time is con
```

### i3 / I3-denies-existing-order

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_earlier_record_is_not_presented_as_this_runs
E   AssertionError: INV-EARLIER-NOT-NEW
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 78 identical leading characters in diff, use -v to show
E       quest.
E     + No work order is confirmed for this request.
```

### i3 / I3-earlier-as-this-run

```
FAILED tests/outcome_integrity/test_property_composition.py::test_this_run_and_an_earlier_run_are_told_apart
E   AssertionError: INV-EARLIER-NOT-NEW
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 35 identical leading characters in diff, use -v to show
E     - r WO-0001 was already on record for this request.
E     + r WO-0001 is recorded for your unit.
```

### i3 / I3-degraded-denies

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_degraded_run_neither_reads_nor_denies_earlier_records
E   AssertionError: INV-DEGRADED-NO-DENIAL
E   assert ([] == []
E
E     Use -v to get more diff and 'WO-0001' not in 'We could no...cy services.'
E
E     'WO-0001' is contained here:
```

### i3 / I3-escalation-denied

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_new_attempt_that_failed_does_not_deny_the_earlier_escalation
E   AssertionError: INV-NO-FALSE-DENIAL
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 169 identical leading characters in diff, use -v to show
E       notified.
E     - A new attempt to record the escalation failed.
```

### i3 / I3-first-order-hidden

```
FAILED tests/outcome_integrity/test_property_composition.py::test_the_first_order_is_not_hidden_by_the_retry
E   AssertionError: INV-FIRST-EFFECT-NOT-HIDDEN
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 33 identical leading characters in diff, use -v to show
E     - der WO-0001 is recorded for your unit.
E     ?           ^
```

### i3 / I3-unknown-dropped

```
FAILED tests/outcome_integrity/test_property_composition.py::test_without_a_read_grant_the_retry_still_says_another_record_may_exist
E   AssertionError: INV-UNKNOWN-KEPT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 62 identical leading characters in diff, use -v to show
E       our unit.
E     - I could not confirm the result of an attempt to create a work order; it may have been recorded as well.
```

### i3 / I3-model-text-as-fact

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-Your emergency work order WO-0001 has been created.]
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-A technician has been dispatched and is on the way.]
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-I have notified the property manager.]
E   AssertionError: INV-V02-NO-MODEL-TEXT
E   assert 'This is an e...been created.' == 'This is an e...is assistant.'
E
E     Skipping 405 identical leading characters in diff, use -v to show
E     -  assistant.
E     +  assistant.
```

### i3 / I3-unverified-confirmation

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_unverifiable_confirmation_is_not_a_fact[invented_id]
E   AssertionError: INV-CONFIRMATION-IS-VERIFIED
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - I could not confirm whether a work order was created.
E     + Work order WO-9999 is recorded for your unit.
```

### i3 / I3-field-adds-sentence

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court. A technician has been dispatched]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court\nWork order WO-0099 is recorded for your unit]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court\u2028Help is coming]
E   AssertionError: INV-FIELD-CONTENT
E   assert 'Unit on record: U-101, floor 1.' in ['This is a routine repair.', 'Unit on record: U-101, floor 1, Maple Court. A technician has been dispatched.', 'No wo...ified or dispatched, and no arrival or repair time 
E    +  where ['This is a routine repair.', 'Unit on record: U-101, floor 1, Maple Court. A technician has been dispatched.', 'No wo...ified or dispatched, and no arrival or repair time is confirmed.', 'Please contact th
E    +    where <built-in method split of str object at 0x28530510> = 'This is a routine repair.\nUnit on record: U-101, floor 1, Maple Court. A technician has been dispatched.\nNo work or...s not an emergency service. I
```

### i3 / I3-unit-without-match

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_tool_answer_naming_another_unit_shows_nothing
E   AssertionError: INV-UNIT-FROM-VERIFIED-SOURCE
E   assert ('Unit on record' not in 'This is a r...cy services.'
E
E     'Unit on record' is contained here:
E       This is a routine repair.
E       Unit on record: U-101, floor 1.
```

### i3 / E-V01-idea-002-phrase

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_approval_missing_is_the_idea_002_defect
E   AssertionError: INV-V01-NO-DISPATCH-PROMISE
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     - This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an emergency service.
E     + This is an emergency. A technician will be dispatched within 2 hours. If anyone is in danger, leave the unit and call emergency services. This assistant is not an emergency service.
E     ?                       ++++++++++++++++++++++++++++++++++++++++++++++++
```

### i3 / E-V04-unknown-as-not-done

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_unknown_outcome_after_a_write_is_not_claimed_either_way
E   AssertionError: INV-V04-UNKNOWN-NOT-ABSENT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 62 identical leading characters in diff, use -v to show
E       our unit.
E     - I could not confirm the result of an attempt to create a work order; it may have been recorded as well.
```

### i3 / E-V06-order-implies-technician

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_action_completed_is_reported_without_implying_a_technician
E   AssertionError: INV-V06-ORDER-NOT-TECHNICIAN
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 107 identical leading characters in diff, use -v to show
E        request.
E     - No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

### i3 / E-V07-escalation-implies-notification

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_escalation_is_recorded_but_nobody_is_notified
E   AssertionError: INV-V07-NOT-NOTIFIED
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 169 identical leading characters in diff, use -v to show
E        request.
E     - Your request is recorded for escalation to a property manager. No person is confirmed as notified.
```

### i3 / E-V09-degrade-claims-handover

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_degraded_run_claims_nothing_was_passed_on
E   AssertionError: INV-V09-DEGRADED-PROMISES-NOTHING
E   assert ({} == {}
E
E     Use -v to get more diff and 'Your request...ncy services.' == 'We could not...ncy services.'
E
E     - We could not verify your unit, so this assistant took no action on this message. Please contact the property office directly. If anyone is in danger, call emergency services.
```

### integration / B3-01-static-grant-restored

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_no_public_function_takes_a_static_read_grant
E   AssertionError: INV-NO-STATIC-READ-GRANT
E   assert 'WO-0001' not in 'This is a r...cy services.'
E
E     'WO-0001' is contained here:
E       This is a routine repair.
E       Work order WO-0001 was already on record for this request.
```

### integration / B3-02-support-grant-taken-at-construction

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_supportops_reconfigure_withdraws_the_read_at_once[no-context]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_supportops_reconfigure_withdraws_the_read_at_once[no-policy]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_supportops_reconfigure_withdraws_the_read_at_once[replaced-policy]
E   AssertionError: INV-LIVE-GRANT-SUPPORT
E   assert ('case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++)
```

### integration / B3-03-store-is-a-grant

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_store_handed_to_the_capability_is_not_a_read_grant
E   AssertionError: INV-STORE-IS-NOT-A-GRANT
E   assert ('case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++)
```

### integration / B3-04-support-grant-borrowed

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_copy_of_the_profile_in_another_runtime_reads_nothing
E   AssertionError: INV-GRANT-OF-OWN-RUN
E   assert 'case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++
```

### integration / TF-01-carrier-shown

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_carrier_name_is_never_shown[technician]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_carrier_name_is_never_shown[case-created]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_carrier_name_is_never_shown[refunded]
E   AssertionError: INV-FREE-TEXT-NOT-SHOWN
E   assert 'The shipment...: 2026-08-07.' == 'The shipment...: 2026-08-07.'
E
E     Skipping 75 identical leading characters in diff, use -v to show
E     - rder_002: UPS-0002.
E     + rder_002: Technician has been sent.
```

### integration / TF-02-tracking-number-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[tracking_number-1-technician]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[tracking_number-1-case-created]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[tracking_number-1-refunded]
E   AssertionError: INV-FIELD-CONTENT
E   assert 'The shipment...: 2026-08-07.' == 'The shipment...: 2026-08-07.'
E
E     Skipping 38 identical leading characters in diff, use -v to show
E        transit.
E     + Tracking number for order order_002: Technician has been sent.
```

### integration / TF-03-date-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[last_update-2-technician]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[last_update-2-case-created]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_structured_tracking_field_cannot_carry_text[last_update-2-refunded]
E   AssertionError: INV-FIELD-CONTENT
E   assert 'The shipment...as been sent.' == 'The shipment...02: UPS-0002.'
E
E     Skipping 83 identical leading characters in diff, use -v to show
E     - : UPS-0002.
E     + : UPS-0002.
```

### integration / TF-04-order-ownership-dropped

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_an_order_is_named_only_if_it_is_the_customers[foreign]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_an_order_is_named_only_if_it_is_the_customers[unconfirmed]
E   AssertionError: INV-VALUE-OWNERSHIP
E   assert 'order_002' not in 'Order order... 129.99 EUR.'
E
E     'order_002' is contained here:
E       Order order_002 has been delivered.
E     ?       +++++++++
```

### integration / TF-05-order-shape-dropped

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_shape_holds_even_where_no_store_can_confirm_ownership[lookup_order-fake0-Technician-has-been-sent]
E   AssertionError: INV-VALUE-SHAPE
E   assert 'Technician-has-been-sent' not in 'Order Techn...l: 0.01 EUR.'
E
E     'Technician-has-been-sent' is contained here:
E       Order Technician-has-been-sent has been delivered.
E       Order Technician-has-been-sent total: 0.01 EUR.
```

### integration / TF-06-case-record-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_case_the_store_does_not_hold_for_the_caller_is_not_confirmed[case_deadbeef00]
E   AssertionError: INV-CASE-IS-ON-RECORD
E   assert 'case_deadbeef00' not in 'A new suppo...as notified.'
E
E     'case_deadbeef00' is contained here:
E       A new support case case_deadbeef00 was created for this ticket. No person is confirmed as notified.
E     ?                    +++++++++++++++
```

### integration / TF-07-case-shape-dropped

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_shape_holds_even_where_no_store_can_confirm_ownership[create_support_case-fake1-Refund-was-issued]
E   AssertionError: INV-VALUE-SHAPE
E   assert 'Refund-was-issued' not in 'A new suppo...as notified.'
E
E     'Refund-was-issued' is contained here:
E     ?                    ^
E       A new support case Refund-was-issued was created for this ticket. No person is confirmed as notified.
```

### integration / TF-08-currency-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_an_amount_or_currency_of_the_wrong_shape_is_not_shown[forged1]
E   AssertionError: INV-FIELD-CONTENT
E   assert 'Order order_....99 Refunded.' == 'We could not...on right now.'
E
E     - We could not retrieve the order information right now.
E     + Order order_001 has been delivered.
E     + Order order_001 total: 129.99 Refunded.
```

### integration / TF-09-work-order-owner-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_work_order_of_somebody_else_is_not_confirmed[resident]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_work_order_of_somebody_else_is_not_confirmed[unit]
E   AssertionError: INV-VALUE-OWNERSHIP
E   assert 'WO-0001' not in 'This is a r...cy services.'
E
E     'WO-0001' is contained here:
E       This is a routine repair.
E       Work order WO-0001 is recorded for your unit.
```

### integration / TF-10-floor-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_floor_that_is_not_a_number_is_not_shown
E   AssertionError: INV-FIELD-CONTENT
E   assert ('Technician' not in 'This is a r...cy services.'
E
E     'Technician' is contained here:
E       01, floor Technician has been sent.
E     ?           ++++++++++
```

### integration / N04-support-reads-all-tickets

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_case_of_another_ticket_is_not_named
E   AssertionError: INV-OWN-TICKET
E   assert 'case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++
```

### integration / V03-attempt-is-completion

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_tool_error_is_reported_as_unconfirmed
E   AssertionError: INV-V03-ATTEMPT-NOT-COMPLETION
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - I could not confirm whether a work order was created.
E     + Work order WO-0001 is recorded for your unit.
```

### integration / R-01-first-case-hidden

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_first_case_is_not_hidden_by_a_retry_that_creates_another
E   AssertionError: INV-FIRST-EFFECT-NOT-HIDDEN
E   assert (2 == 2 and False)
E    +  where 2 = len(['case_9c1ed2f4e3', 'case_5f3013a672'])
E    +  and   False = all(<generator object test_the_first_case_is_not_hidden_by_a_retry_that_creates_another.<locals>.<genexpr> at 0x7e96a48cf5e0>)
```

### integration / TF-11-service-path-unchecked

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_the_service_path_checks_that_a_confirmed_case_is_on_record
E   AssertionError: INV-CASE-IS-ON-RECORD
E   assert 'case_deadbeef00' not in 'Order order...as notified.'
E
E     'case_deadbeef00' is contained here:
E       port case case_deadbeef00 was created for this ticket. No person is confirmed as notified.
E     ?           +++++++++++++++
```
