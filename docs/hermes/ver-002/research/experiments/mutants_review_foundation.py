"""Independent controls of the foundation review. P##: the security property of a HERMES-VER-001 mutant
whose anchor no longer exists, re-expressed on the I1 code. N##: properties without a control in I1."""

OUT = "src/hermes_capabilities/outcomes.py"
SO = "src/hermes_capabilities/supportops/capability.py"
AG = "src/hermes_capabilities/supportops/agent.py"
PMR = "src/hermes_capabilities/property_maintenance/records.py"
PMC = "src/hermes_capabilities/property_maintenance/composer.py"
PMCAP = "src/hermes_capabilities/property_maintenance/capability.py"
PMS = "src/hermes_capabilities/property_maintenance/store.py"
ST = "src/supportops_agent/business/store.py"
ALL = ["tests/outcome_integrity"]


def m(id, guarantee, path, old, new, tests=ALL):
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests)


PORTED = [
    m("P03-attempt-is-completion", "an attempt is not a result", OUT,
      "Execution.NOT_RETURNED, Outcome.UNKNOWN, MappingProxyType({}),",
      'Execution.NOT_RETURNED, Outcome.COMPLETED, MappingProxyType({"ref": "WO-0001"}),'),
    m("P05-refusal-is-completion", "a refusal is not a creation", PMCAP,
      'return Reading.failed() if outcome in _REFUSED else Reading.unknown()',
      'return Reading.completed(ref="WO-0000") if outcome in _REFUSED else Reading.unknown()'),
    m("P11-support-always-confirmed", "confirmation only from a record", SO,
      "llm_text, record_confirmed=created, confirmed_refs=report.refs\n",
      "llm_text, record_confirmed=True, confirmed_refs=report.refs\n"),
    m("P13-handler-not-observed", "outcome comes from the execution path", SO,
      "recorder.observe(spec, _CASE_SUBJECT, _read_case) if spec.name == _CASE_TOOL else spec", "spec"),
    m("P14-model-chooses-subject", "subject only from trusted parameters", OUT,
      '            raise ValueError("subject must come from trusted parameters")', "            pass"),
    m("P16-earlier-record-backs-claim", "an earlier record does not back a new claim", SO,
      "created = len(report.refs) > len(report.existing) and not (report.failed or report.unknown)",
      "created = bool(journal.on_record(_CASE_TOOL)) or bool(report.refs)"),
]

NEW = [
    m("N01-escalation-read-ignores-request", "only this request's escalation", PMS,
      'e.get("resident_id") == resident_id and e.get("request_id") == request_id',
      'e.get("resident_id") == resident_id'),
    m("N02-pm-store-read-without-tenant-check", "store read refuses a foreign tenant", PMR,
      "    store.require_tenant(subject.tenant)\n", ""),
    m("N03-support-store-read-without-tenant-check", "store read refuses a foreign tenant", SO,
      "    store.require_tenant(subject.tenant)\n", ""),
    m("N04-support-reads-all-tickets", "only the run's ticket", ST,
      "for c in self._cases.values() if c.ticket_id == ticket_id]", "for c in self._cases.values()]"),
    m("N05-pm-order-read-ignores-resident", "only this resident's orders", PMS,
      "if self._origins.get(i) == (resident_id, request_id)]",
      "if self._origins.get(i, (None, None))[1] == request_id]"),
    m("N06-pm-read-ignores-operation-grant", "only operations the profile allows", PMR,
      "return [r for r in records if r.operation in readable]", "return records"),
    m("N07-unreadable-is-empty", "an unreadable store is not an empty one", OUT,
      "                except Exception:  # noqa: BLE001 - unreadable is not \"no records\"\n                    pass",
      "                except Exception:  # noqa: BLE001 - unreadable is not \"no records\"\n                    self._stored = ()"),
    m("N08-label-unbounded", "a label is bounded printable text", OUT,
      "ok = 0 < len(value) <= 80 and value.isprintable()", "ok = True"),
    m("N09-replaced-policy-still-reads", "a replaced policy grants no read", AG,
      "if self._policy is not None and type(self._policy) is not AllowListPolicy:", "if False:"),
    m("N10-approval-tool-grants-read", "approval-gated tool grants no read", AG,
      "if spec is None or spec.requires_approval or self._context is None:",
      "if spec is None or self._context is None:"),
    m("N11-closed-journal-records", "a closed journal takes no records", OUT,
      "if self._closed or self.subject != subject:", "if self.subject != subject:"),
]

MUTANTS = PORTED + NEW
