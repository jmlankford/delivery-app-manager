# API Research Findings

Researched prior to V1 planning. These findings directly constrain what can and
cannot be built. All findings are from official documentation unless noted.

---

## (a) Square Catalog API — 86 status on CatalogModifier objects

**Question:** Can you programmatically set availability / 86 status on
individual CatalogModifier objects?

### Finding: Yes — via single-modifier list restructuring (Approach B)

Two workarounds were investigated. Approach A (delete/restore) is ruled out.
Approach B (single-modifier lists) is the implementation path for V1.

---

#### Approach A: Delete-and-restore — RULED OUT

`DELETE /v2/catalog/object/{object_id}` is a **soft delete** (sets `is_deleted:
true`), not hard delete. The modifier disappears from ordering UIs and linked
delivery platforms. However:

- **Cannot be reversed with the same ID.** Square docs state explicitly: "the
  ID and version of the new object won't match those of the deleted object."
- Restoration requires creating a new object with a new ID, **permanently
  breaking references** in orders and inventory.
- Repeated delete/recreate cycles double catalog size and degrade performance.

**Verdict: Not viable for timed 86'ing. Do not use.**

---

#### Approach B: Single-modifier lists — CONFIRMED VIABLE

**Concept:** Restructure each individually-86'able modifier as its own
single-modifier list. Square explicitly allows modifier lists with exactly one
modifier. Once structured this way, `UpdateItemModifierLists` can disable a
single-modifier list on any item — effectively 86'ing that individual modifier
on those items.

**One-time catalog setup (migration, not per-86-cycle):**

Each modifier that may be individually 86'd gets its own list:
- "Jalapeños" → modifier list `Jalapeños` containing only modifier `Jalapeños`
- "Avocado" → modifier list `Avocado` containing only modifier `Avocado`
- etc.

**86 a modifier on one or more items:**

```
POST /v2/catalog/update-item-modifier-lists
{
  "item_ids": ["TACO_ITEM_ID", "BOWL_ITEM_ID"],
  "modifier_lists_to_disable": ["JALAPENOS_LIST_ID"]
}
```

**Restore:**

```
POST /v2/catalog/update-item-modifier-lists
{
  "item_ids": ["TACO_ITEM_ID", "BOWL_ITEM_ID"],
  "modifier_lists_to_enable": ["JALAPENOS_LIST_ID"]
}
```

- Up to 1,000 item IDs per call
- Requires `ITEMS_WRITE` permission
- **Fully reversible** — no data loss, no ID changes, no broken references
- **Propagates in real-time** to Square Online and linked delivery platforms
- **UI behavior:** modifier cleanly disappears from ordering UI; does not show
  as grayed-out or unavailable — appropriate for 86'ing

**Scalability:** With ~20 independently-86'able modifiers, setup creates 20
additional catalog objects (negligible). Each 86/restore is a single API call.

---

**Items are fully supported (no restructuring needed):**

```
POST /v2/catalog/batch-upsert
{
  "batches": [{
    "objects": [{
      "type": "ITEM",
      "id": "ITEM_ID",
      "absent_at_location_ids": ["LOCATION_ID"]    // 86
      // present_at_location_ids: ["LOCATION_ID"]  // restore
    }]
  }]
}
```

### Pre-build requirement

The single-modifier-list approach requires a **one-time catalog migration** in
Square before the app's 86 feature can manage individual modifiers. This
migration maps which modifiers Bloom & Rose needs to be able to 86 individually,
restructures them as single-item lists, and records the list IDs in the app's
database. This is a setup step, not ongoing overhead.

---

## (b) Square Locations API — Business hours and special hours

**Question:** Can you programmatically set regular and special/holiday hours?

### Regular weekly hours — YES, fully supported

```
PUT /v2/locations/{location_id}
Authorization: Bearer {ACCESS_TOKEN}
Square-Version: {api_version}

{
  "location": {
    "business_hours": {
      "periods": [
        {
          "day_of_week": "MON",
          "start_local_time": "11:00:00",
          "end_local_time": "22:00:00"
        },
        {
          "day_of_week": "TUE",
          "start_local_time": "11:00:00",
          "end_local_time": "22:00:00"
        }
      ]
    }
  }
}
```

- `day_of_week`: MON, TUE, WED, THU, FRI, SAT, SUN
- Times are local (not UTC), format HH:MM:SS
- Up to 10 periods per day (split shifts supported)
- Omitting a day closes it
- Fires `location.updated` webhook on every update

### Special / holiday hours — NOT supported via API

Square has no API for date-specific hour overrides. Confirmed:

- No `special_hours`, `holiday_hours`, or `closed_dates` field on `Location`
- "Restricted Dates" feature exists in Square Dashboard UI only — no API
- Feature requests for this capability are open and unresolved as of 2026
- Special hours must be managed manually in the Square Dashboard

**Implication:** The app can manage regular weekly schedules programmatically.
Date-specific overrides (holidays, one-off closures) must either be managed
in Square's dashboard directly, or tracked as app-side override records that
update the Location's `business_hours` temporarily and restore afterward.

---

## (c) Uber Eats API — Access path for independent restaurants

**Question:** Can an independent (non-enterprise) restaurant update Uber Eats
store hours via API?

### Finding: Not accessible without a formal partnership

All Uber Eats Marketplace APIs — including store hours — require:

- NDA and API licensing agreement
- Active engagement with an Uber Eats **partner manager**
- Written approval from Uber

This is a business partnership process, not a developer signup. There is no
self-service tier, no "lite" program, and no documented path for independent
restaurants to gain API access on their own.

**Square → Uber Eats integration** exists (relaunched May 2025) but is
dashboard UI only. It allows manually adjusting hours through Square's
interface at: Settings → Account and Settings → Online sales channel →
Uber Eats → Manage. This is not accessible via API.

### Verdict for V1

Uber Eats hours **cannot be managed programmatically** for this restaurant.
Remove from V1 hours scope. Note in PLANNING.md.

---

## (d) Square hours propagation to DoorDash and Grubhub

**Question:** When Square `business_hours` change via API, does that
automatically propagate to linked DoorDash and Grubhub stores?

### Finding: Confirmed for menu hours; unconfirmed for location hours

| Data type | DoorDash | Grubhub |
|---|---|---|
| Menu item availability (86'd items) | ✅ Confirmed sync | ✅ Confirmed sync |
| Menu-level hours (when a menu is active) | ✅ Confirmed sync | ✅ Confirmed sync |
| Location `business_hours` via API | ⚠️ Not confirmed | ⚠️ Not confirmed |
| Holiday / special hours | ❌ Must be set in Merchant Portal manually | ❌ Not documented as syncing |

**The critical unknown:** Whether updating `business_hours` on the Square
`Location` object via the API triggers the same sync to DoorDash/Grubhub
as a dashboard edit does. DoorDash's own docs state "your store hours are
based on the hours set in your POS system" but do not confirm that an API
update triggers the push. Dashboard changes are known to work; API changes
are undocumented.

**DoorDash explicitly states:** holiday hours must be added in their Merchant
Portal — they do not sync from Square regardless of how Square is updated.

### Required before building

**Run an empirical test before committing to the hours-sync feature:**

1. Update Monday's `business_hours` via `PUT /v2/locations/{location_id}` 
   (shift close time by 15 minutes)
2. Wait 10 minutes
3. Check DoorDash Merchant Portal and Grubhub Restaurant Hub
4. If both reflect the change → sync is confirmed, build the feature
5. If neither changes → hours must be pushed to each platform separately,
   which is blocked by enterprise-only APIs (see (c))
6. Revert the test change

This is a 20-minute manual test that gates the entire hours-management feature.

---

## Summary table

| Feature | Buildable in V1? | Notes |
|---|---|---|
| Square regular hours via API | ✅ Yes | `PUT /v2/locations/{location_id}` |
| Square special/holiday hours via API | ❌ No | Dashboard only |
| Square → DoorDash hours sync | ⚠️ Test required | Menu hours confirmed; location hours unconfirmed |
| Square → Grubhub hours sync | ⚠️ Test required | Same as DoorDash |
| Uber Eats hours via API | ❌ No | Enterprise partner process only |
| 86 individual modifier via API | ❌ No | Read-only `sold_out`; workaround is modifier-list-level |
| 86 modifier list via API | ✅ Yes | `POST /v2/catalog/update-item-modifier-lists` |
| 86 item via API | ✅ Yes | `absent_at_location_ids` on `CatalogObject` |
