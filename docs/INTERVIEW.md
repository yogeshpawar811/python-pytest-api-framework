# 100 interview questions and answers

## 1. How do you explain status codes in HTTP testing?
201 creation, 200 replay, 401 invalid authentication, 403 forbidden, 422 invalid input.

## 2. How do you explain methods in HTTP testing?
GET reads and POST creates in this demo.

## 3. How do you explain headers in HTTP testing?
Bearer token and Idempotency-Key are sent as headers.

## 4. How do you explain timeouts in HTTP testing?
Client uses bounded request timeouts.

## 5. How do you explain sessions in HTTP testing?
Requests Session reuses connections and stores headers.

## 6. How do you explain content types in HTTP testing?
JSON bodies are validated by FastAPI.

## 7. How do you explain pagination in HTTP testing?
Not implemented; test page boundaries and stable ordering.

## 8. How do you explain rate limits in HTTP testing?
Not implemented; test throttling and recovery.

## 9. How do you explain safe methods in HTTP testing?
GET should not mutate state.

## 10. How do you explain idempotent methods in HTTP testing?
Repeated identical idempotent operations should not duplicate effects.

## 11. How do you explain JWT signature in Authentication testing?
HS256 signature verified against demo secret.

## 12. How do you explain expiry in Authentication testing?
Expired tokens return 401.

## 13. How do you explain issuer in Authentication testing?
Issuer must equal demo.

## 14. How do you explain audience in Authentication testing?
Audience must equal bank.

## 15. How do you explain subject in Authentication testing?
Subject identifies synthetic role.

## 16. How do you explain role separation in Authentication testing?
Separate admin and customer passwords.

## 17. How do you explain token tampering in Authentication testing?
Wrong signing key must return 401.

## 18. How do you explain secret rotation in Authentication testing?
Not implemented; use managed keys and rotation tests.

## 19. How do you explain OAuth distinction in Authentication testing?
Demo token endpoint is not an OAuth authorization server.

## 20. How do you explain credential masking in Authentication testing?
Never log real tokens or passwords.

## 21. How do you explain row locks in PostgreSQL testing?
SELECT FOR UPDATE serializes account changes.

## 22. How do you explain atomicity in PostgreSQL testing?
Debit, payment and event commit together.

## 23. How do you explain rollback in PostgreSQL testing?
Exceptions roll back the transaction.

## 24. How do you explain unique constraints in PostgreSQL testing?
Account plus idempotency key is unique.

## 25. How do you explain foreign keys in PostgreSQL testing?
Payment references account and event references payment.

## 26. How do you explain parameter binding in PostgreSQL testing?
SQL placeholders separate values from SQL syntax.

## 27. How do you explain isolation in PostgreSQL testing?
Row locks protect the tested account-level invariant.

## 28. How do you explain deadlocks in PostgreSQL testing?
Not explicitly tested; use ordered locking and bounded retries.

## 29. How do you explain connection lifecycle in PostgreSQL testing?
Context-managed connections close after transactions.

## 30. How do you explain test cleanup in PostgreSQL testing?
Unique test accounts isolate cases; persistent demo data needs cleanup.

## 31. How do you explain idempotency key in Payments testing?
Client supplies a key scoped to account.

## 32. How do you explain replay in Payments testing?
Same payload returns existing payment.

## 33. How do you explain conflict in Payments testing?
Different payload with same key returns 409.

## 34. How do you explain insufficient funds in Payments testing?
No debit when funds are insufficient.

## 35. How do you explain boundary amounts in Payments testing?
Test zero, negative, exact balance and over-limit amounts.

## 36. How do you explain beneficiary validation in Payments testing?
Only known demo beneficiaries accepted.

## 37. How do you explain external outage in Payments testing?
Stub returns 503 before debit.

## 38. How do you explain event consistency in Payments testing?
Event row committed with payment, not actual notification delivery.

## 39. How do you explain concurrent debit in Payments testing?
Two competing requests cannot both overspend.

## 40. How do you explain timeout after commit in Payments testing?
Not implemented in this framework; retry same key and reconcile.

## 41. How do you explain JSON Schema in Contracts testing?
Independent payment response schema validates shape.

## 42. How do you explain required fields in Contracts testing?
Missing required fields violate schema.

## 43. How do you explain extra properties in Contracts testing?
Unexpected properties rejected.

## 44. How do you explain UUID format in Contracts testing?
FormatChecker checks UUID.

## 45. How do you explain OpenAPI in Contracts testing?
FastAPI generates OpenAPI; smoke check verifies paths.

## 46. How do you explain backward compatibility in Contracts testing?
Preserve compatible fields and semantics.

## 47. How do you explain consumer contracts in Contracts testing?
Not implemented; use consumer expectations and provider verification.

## 48. How do you explain negative payloads in Contracts testing?
Malformed input must fail without side effects.

## 49. How do you explain strict types in Contracts testing?
Strict integer fields reject strings and booleans.

## 50. How do you explain schema drift in Contracts testing?
Compare independent schema against responses.

## 51. How do you explain fixtures in PyTest testing?
Fixtures create clients and unique accounts.

## 52. How do you explain parametrize in PyTest testing?
One test function runs multiple data cases.

## 53. How do you explain assertions in PyTest testing?
Check status, payload and database effects.

## 54. How do you explain markers in PyTest testing?
Markers can select suites; not configured yet.

## 55. How do you explain xdist in PyTest testing?
Two workers run regression concurrently.

## 56. How do you explain worker isolation in PyTest testing?
Unique account IDs avoid cross-worker collisions.

## 57. How do you explain test IDs in PyTest testing?
Parameter IDs identify failing inputs.

## 58. How do you explain setup in PyTest testing?
Fixture provisions account.

## 59. How do you explain teardown in PyTest testing?
Client sessions close after test.

## 60. How do you explain flaky tests in PyTest testing?
Investigate nondeterminism rather than hide with retries.

## 61. How do you explain BOLA in Security testing?
Customer cannot access other-prefixed accounts.

## 62. How do you explain RBAC in Security testing?
Admin-only creation is enforced.

## 63. How do you explain mass assignment in Security testing?
Extra request fields rejected.

## 64. How do you explain SQL injection in Security testing?
Parameterized SQL prevents input becoming SQL syntax.

## 65. How do you explain authentication failure in Security testing?
Invalid token returns 401.

## 66. How do you explain authorization failure in Security testing?
Valid identity without permission returns 403.

## 67. How do you explain least privilege in Security testing?
Restrict database and service credentials in production.

## 68. How do you explain synthetic data in Security testing?
All records are fabricated.

## 69. How do you explain dependency audit in Security testing?
pip-audit checks installed dependency inventory.

## 70. How do you explain audit limitations in Security testing?
No known findings does not establish application security.

## 71. How do you explain HTTP stub in Integration testing?
External FastAPI process simulates validation.

## 72. How do you explain service health in Integration testing?
Health endpoints confirm readiness.

## 73. How do you explain Docker Compose in Integration testing?
Compose runs API, external service and database.

## 74. How do you explain network names in Integration testing?
Service names resolve within Compose network.

## 75. How do you explain database readiness in Integration testing?
pg_isready checks database availability.

## 76. How do you explain failure injection in Integration testing?
Jane beneficiary triggers synthetic outage.

## 77. How do you explain retry limits in Integration testing?
No automatic retries in payment path.

## 78. How do you explain correlation IDs in Integration testing?
Not implemented; propagate request identifiers.

## 79. How do you explain observability in Integration testing?
CI collects logs and reports.

## 80. How do you explain service boundaries in Integration testing?
Two HTTP processes, not eight independently deployed services.

## 81. How do you explain Excel in Data testing?
Workbook round-trip drives parameterized payment assertions.

## 82. How do you explain JSON in Data testing?
JSON Schema stored as JSON.

## 83. How do you explain CSV in Data testing?
CSV not implemented.

## 84. How do you explain expected results in Data testing?
Expected status is specified before execution.

## 85. How do you explain boundary values in Data testing?
Test exact balance and invalid amounts.

## 86. How do you explain equivalence classes in Data testing?
Group inputs by expected behavior.

## 87. How do you explain unique accounts in Data testing?
UUIDs avoid collisions.

## 88. How do you explain data independence in Data testing?
Each test provisions its own account.

## 89. How do you explain reproducibility in Data testing?
Dependency inventory helps reproduce environment.

## 90. How do you explain test oracles in Data testing?
Independent expected values prevent tautological assertions.

## 91. How do you explain quality gates in CI testing?
Tests and audit block successful CI.

## 92. How do you explain JUnit in CI testing?
JUnit XML records outcomes.

## 93. How do you explain Allure in CI testing?
Allure raw results are exported.

## 94. How do you explain coverage in CI testing?
Server coverage is collected separately.

## 95. How do you explain artifact retention in CI testing?
Artifacts retain execution evidence.

## 96. How do you explain dependency inventory in CI testing?
pip freeze records installed versions.

## 97. How do you explain lockfiles in CI testing?
Full lockfile not yet committed.

## 98. How do you explain blocking audit in CI testing?
Known findings fail the workflow.

## 99. How do you explain parallel jobs in CI testing?
xdist runs two test workers.

## 100. How do you explain release evidence in CI testing?
Publish only verified results and limitations.
