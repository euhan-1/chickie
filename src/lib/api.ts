import { supabase } from "@/lib/supabase";
import type { Tables, TablesUpdate } from "@/types/database";
import type { InventoryItem, PurchaseRecord } from "@/types/inventory";

const API_URL = import.meta.env.VITE_API_URL;

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const {
    data: { session },
  } = await supabase.auth.getSession();

  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(session ? { Authorization: `Bearer ${session.access_token}` } : {}),
      ...init?.headers,
    },
  });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // non-JSON error body; fall back to statusText
    }
    throw new ApiError(res.status, message);
  }

  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export interface StoreBundle {
  suppliers: Tables<"suppliers">[];
  inventory_items: Tables<"inventory_items">[];
  purchase_records: Tables<"purchase_records">[];
  customers: Tables<"customers">[];
  customer_orders: Tables<"customer_orders">[];
  feedback_records: Tables<"feedback_records">[];
  promotions: Tables<"promotions">[];
}

export type ProfileRow = {
  id: string;
  organization_id: string;
  name: string;
  email: string;
  role: string;
  avatar_url: string | null;
  bio: string;
  phone: string;
  theme: string;
  accent_color: string;
  provider: string;
};

export interface CreateAccountParams {
  orgName: string;
  userName: string;
  role: string;
  seedDemo: boolean;
}

function toInventoryItemBody(item: Omit<InventoryItem, "id">) {
  return {
    name: item.name,
    category: item.category,
    supplier_id: item.supplierId || null,
    unit: item.unit,
    quantity: item.quantity,
    par: item.par,
    reorder_point: item.reorderPoint,
    unit_cost: item.unitCost,
  };
}

export const api = {
  getStoreData: () => apiFetch<StoreBundle>("/api/v1/store"),

  submitOrder: (records: Omit<PurchaseRecord, "id" | "delivered">[]) =>
    apiFetch<{ purchase_records: Tables<"purchase_records">[]; inventory_items: Tables<"inventory_items">[] }>(
      "/api/v1/purchase-records",
      {
        method: "POST",
        body: JSON.stringify(
          records.map((r) => ({
            item_id: r.itemId,
            supplier_id: r.supplierId || null,
            date: r.date,
            expected_delivery: r.expectedDelivery,
            quantity: r.quantity,
            unit_price: r.unitPrice,
          })),
        ),
      },
    ),

  markDelivered: (id: string) =>
    apiFetch<Tables<"purchase_records">>(`/api/v1/purchase-records/${id}/deliver`, { method: "PATCH" }),

  addInventoryItem: (item: Omit<InventoryItem, "id">) =>
    apiFetch<Tables<"inventory_items">>("/api/v1/inventory-items", {
      method: "POST",
      body: JSON.stringify(toInventoryItemBody(item)),
    }),

  updateInventoryItem: (id: string, item: Omit<InventoryItem, "id">) =>
    apiFetch<Tables<"inventory_items">>(`/api/v1/inventory-items/${id}`, {
      method: "PATCH",
      body: JSON.stringify(toInventoryItemBody(item)),
    }),

  deleteInventoryItem: (id: string) =>
    apiFetch<{ id: string }>(`/api/v1/inventory-items/${id}`, { method: "DELETE" }),

  activatePromotion: (id: string) =>
    apiFetch<Tables<"promotions">>(`/api/v1/promotions/${id}/activate`, { method: "PATCH" }),

  getMyProfile: async (): Promise<ProfileRow | null> => {
    try {
      return await apiFetch<ProfileRow>("/api/v1/profiles/me");
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) return null;
      throw err;
    }
  },

  updateMyProfile: (patch: TablesUpdate<"profiles">) =>
    apiFetch<ProfileRow>("/api/v1/profiles/me", {
      method: "PATCH",
      body: JSON.stringify(patch),
    }),

  createAccount: (params: CreateAccountParams) =>
    apiFetch<{ profile: ProfileRow; seed_warning: string | null }>("/api/v1/accounts", {
      method: "POST",
      body: JSON.stringify({
        org_name: params.orgName,
        user_name: params.userName,
        role: params.role,
        seed_demo: params.seedDemo,
      }),
    }),
};
