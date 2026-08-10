export const DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

// The category (sub-row) a slot belongs to, decided by its slot type.
// `matchType` filters the add-slot dropdown; `keep` filters what shows in the row.
export const CATEGORIES = [
  { label: "Theory", keep: (it) => it.type === "Theory", matchType: (t) => t === "Theory" },
  { label: "Practical", keep: (it) => it.type.startsWith("Practical"), matchType: (t) => t.startsWith("Practical") },
  { label: "Tutorial", keep: (it) => it.type === "Tutorial", matchType: (t) => t === "Tutorial" },
];
