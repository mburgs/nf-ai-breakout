# Toy Telehealth App - Bug Cheatsheet

Below are the major bugs planted in each portion of the stack, with rough complexity ratings (E = Easy, M = Medium, H = Hard).

---

## Python (backend-py)

1. **BUG PY1 (E):** The `get_provider_availability()` route is named `/providers/availabillity` (typo) instead of `/providers/availability`.
2. **BUG PY2 (E):** Off-by-one in `get_appointments` date filter (it excludes the end date).
3. **BUG PY3 (M):** Wrong argument order in a call to `datetime.strptime()` causing an exception.
4. **BUG PY4 (M):** A dictionary is passed by reference into a function, but it's mutated unintentionally.
5. **BUG PY5 (M):** Hard-coded timezone "UTC" but code tries to do local conversion incorrectly in `create_appointment()`.
6. **BUG PY6 (H):** Race condition in `GLOBAL_APPOINTMENTS_CACHE` (a shared list) when two appointments are created simultaneously.
7. **BUG PY7 (E):** Parameter name mismatch for `update_patient()` route (`/patients/<patient_id>` uses `pt_id` in the function signature).
8. **BUG PY8 (M):** The `delete_appointment()` route calls the database with the wrong parameter order (`(id, user_id)` instead of `(user_id, id)`).
9. **BUG PY9 (H):** In `reschedule_appointment()`, attempts to parse a timestamp incorrectly, causing silent data corruption.
10. **BUG PY10 (M):** `requests` usage to call the C# microservice is missing the `http://` prefix, causing a connection error.
11. **BUG PY11 (E):** The test for `test_create_appointment()` references `"/appoinments"` instead of `"/appointments"`.
12. **BUG PY12 (E):** In `test_get_appointments()`, the JSON key is `["results"]` but the actual server response is `["result"]`.
13. **BUG PY13 (H):** Concurrency/locking with the DB transaction in `bulk_update_providers()`, leading to potential partial updates.
14. **BUG PY14 (M):** A subtle pass-by-value vs pass-by-reference issue with a function default arg `def something(opts={})`.
15. **BUG PY15 (M):** Use of string concatenation for SQL instead of parameterized query in `search_patients()` leads to potential injection.

---

## C# (.NET microservice)

1. **BUG CS2 (E):** `ValidateProviderId(-1)` is accepted as valid due to reversed logic in `SomeService.cs`.
2. **BUG CS3 (M):** Off-by-one error in the loop that processes available slots for a provider.
3. **BUG CS4 (M):** The method `SendNotificationAsync` has a swapped parameter signature: `(bool urgent, string msg)` vs `(string msg, bool urgent)`.
4. **BUG CS5 (H):** A concurrency/race condition in `RecordProviderAction` if called multiple times in quick succession.
5. **BUG CS6 (M):** `DateTime.Parse` vs `DateTime.ParseExact` mismatch leads to subtle failures for certain date formats.
7. **BUG CS8 (M):** The DB connection string uses `Host=localhost` instead of reading from environment variables.
8. **BUG CS9 (E):** Some function is `public bool IsProviderAvialable` (typo in name).
9. **BUG CS10 (H):** `Thread.Sleep` used in async code causing deadlocks under load.
10. **BUG CS11 (M):** The test `TestRecordProviderAction` expects a success message "OK" but the code returns "Ok".
11. **BUG CS12 (M):** Casting an `object` to `int` that’s really a `long` in `GetProviderCount()`.
12. **BUG CS13 (H):** Cross-service bug: The microservice expects a JSON field `"providerId"` but Python sends `"provider_id"`.
13. **BUG CS14 (E):** `Program.cs` tries to read environment var `SERVICE_POR` instead of `SERVICE_PORT`.
14. **BUG CS15 (M):** Subtle language nuance with `DateTimeKind.Unspecified` leading to incorrect UTC conversions.

---

## React Frontend (frontend-react)

1. **BUG FE1 (E):** In `App.tsx`, the route to create appointment is `"/api/create_apt"` instead of `"/appointments"`.
2. **BUG FE2 (E):** Off-by-one in the date range selection for the UI (only picks the day before the chosen end date).
3. **BUG FE3 (M):** A type mismatch in `AppointmentFormProps` (defines `providerId: string` but is used as `number`).
4. **BUG FE4 (E):** Hard-coded `localhost:5001` for the microservice call, ignoring environment config.
5. **BUG FE5 (H):** Race condition if the user quickly clicks "Create" twice, causing double booking because state is not updated in time.
6. **BUG FE6 (M):** The time zone displayed in the UI is incorrectly using the user’s local time, even though data is in UTC.
7. **BUG FE7 (H):** `useEffect` calls `fetchAppointments()` in a loop because the dependency array is incorrectly `[appointments]`.
8. **BUG FE8 (M):** The test for `App.test.tsx` uses `getByText("Submit")` but the button is labeled `"submit"`.
9. **BUG FE9 (M):** `ProviderList.tsx` uses `key=index` in a list instead of a stable unique key.
10. **BUG FE10 (E):** Confusion in a spread operator `...formData` that overwrites the `providerId`.
11. **BUG FE11 (M):** The function `handleChange` incorrectly does `setState(e.target.value)` for all fields, ignoring field name.
12. **BUG FE12 (H):** Language nuance: A shared object is mutated by multiple child components.
13. **BUG FE13 (M):** In `App.tsx`, attempt to parse an ISO date with the wrong format string in TypeScript’s `Date` constructor.
14. **BUG FE14 (E):** `npm test` script in `package.json` is pointing to the wrong file name `"test: "react-scripts testX"`.
15. **BUG FE15 (H):** Subtle concurrency bug in the callback of `setState((prev) => ...)` where `prev` is stale.

---
