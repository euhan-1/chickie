import { createContext, useCallback, useEffect, useState, type ReactNode } from "react";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/hooks/use-auth";
import type { InventoryItem, PurchaseRecord, Supplier } from "@/types/inventory";
import type { Customer, CustomerOrder, FeedbackRecord, Promotion } from "@/types/crm";

export interface StoreContextValue {
  loading: boolean;
  inventory: InventoryItem[];
  suppliers: Supplier[];
  purchaseHistory: PurchaseRecord[];
  customers: Customer[];
  promotions: Promotion[];
  submitOrder: (records: Omit<PurchaseRecord, "id" | "delivered">[]) => Promise<void>;
  markDelivered: (id: string) => Promise<void>;
  addInventoryItem: (item: Omit<InventoryItem, "id">) => Promise<string | null>;
  updateInventoryItem: (id: string, patch: Omit<InventoryItem, "id">) => Promise<string | null>;
  deleteInventoryItem: (id: string) => Promise<string | null>;
  activatePromotion: (id: string) => Promise<void>;
}

export const StoreContext = createContext<StoreContextValue | undefined>(undefined);

function errorMessage(err: unknown, fallback: string): string {
  return err instanceof ApiError ? err.message : fallback;
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [inventory, setInventory] = useState<InventoryItem[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [purchaseHistory, setPurchaseHistory] = useState<PurchaseRecord[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [promotions, setPromotions] = useState<Promotion[]>([]);

  const load = useCallback(async () => {
    if (!user) {
      setInventory([]);
      setSuppliers([]);
      setPurchaseHistory([]);
      setCustomers([]);
      setPromotions([]);
      setLoading(false);
      return;
    }

    setLoading(true);

    let data;
    try {
      data = await api.getStoreData();
    } catch (err) {
      console.error("Failed to load store data", err);
      setLoading(false);
      return;
    }

    setSuppliers(
      data.suppliers.map((s) => ({
        id: s.id,
        name: s.name,
        contact: s.contact,
        phone: s.phone,
        categories: s.categories as Supplier["categories"],
        rating: s.rating,
        onTimeRate: s.on_time_rate,
        status: s.status as Supplier["status"],
        lastDelivery: s.last_delivery ?? "",
      })),
    );

    setInventory(
      data.inventory_items.map((i) => ({
        id: i.id,
        name: i.name,
        category: i.category as InventoryItem["category"],
        supplierId: i.supplier_id ?? "",
        unit: i.unit,
        quantity: Number(i.quantity),
        par: Number(i.par),
        reorderPoint: Number(i.reorder_point),
        unitCost: Number(i.unit_cost),
      })),
    );

    setPurchaseHistory(
      data.purchase_records.map((p) => ({
        id: p.id,
        itemId: p.item_id,
        supplierId: p.supplier_id ?? "",
        date: p.date,
        expectedDelivery: p.expected_delivery,
        quantity: Number(p.quantity),
        unitPrice: Number(p.unit_price),
        delivered: p.delivered,
      })),
    );

    const ordersByCustomer = new Map<string, CustomerOrder[]>();
    for (const o of data.customer_orders) {
      const list = ordersByCustomer.get(o.customer_id) ?? [];
      list.push({
        id: o.id,
        date: o.date,
        items: (o.items as unknown as CustomerOrder["items"]) ?? [],
        total: Number(o.total),
        status: o.status as CustomerOrder["status"],
      });
      ordersByCustomer.set(o.customer_id, list);
    }

    const feedbackByCustomer = new Map<string, FeedbackRecord[]>();
    for (const f of data.feedback_records) {
      const list = feedbackByCustomer.get(f.customer_id) ?? [];
      list.push({ id: f.id, orderId: f.order_id ?? "", date: f.date, rating: f.rating, comment: f.comment });
      feedbackByCustomer.set(f.customer_id, list);
    }

    setCustomers(
      data.customers.map((c) => ({
        id: c.id,
        name: c.name,
        email: c.email,
        phone: c.phone,
        joinDate: c.join_date,
        loyaltyPoints: c.loyalty_points,
        tier: c.tier as Customer["tier"],
        favoriteItems: c.favorite_items,
        tags: c.tags,
        orders: ordersByCustomer.get(c.id) ?? [],
        feedback: feedbackByCustomer.get(c.id) ?? [],
      })),
    );

    setPromotions(
      data.promotions.map((p) => ({
        id: p.id,
        title: p.title,
        description: p.description,
        discount: p.discount,
        linkedInventoryItemId: p.linked_inventory_item_id ?? "",
        linkedMenuItems: p.linked_menu_items,
        targetTiers: p.target_tiers as Promotion["targetTiers"],
        targetCustomerIds: p.target_customer_ids,
        expiresOn: p.expires_on ?? "",
        status: p.status as Promotion["status"],
        reason: p.reason,
      })),
    );

    setLoading(false);
  }, [user]);

  useEffect(() => {
    load();
  }, [load]);

  const submitOrder: StoreContextValue["submitOrder"] = async (records) => {
    if (!user) return;
    try {
      await api.submitOrder(records);
    } catch (err) {
      console.error("Failed to submit order", err);
      return;
    }
    await load();
  };

  const markDelivered: StoreContextValue["markDelivered"] = async (id) => {
    try {
      await api.markDelivered(id);
    } catch (err) {
      console.error("Failed to mark delivered", err);
      return;
    }
    setPurchaseHistory((prev) => prev.map((r) => (r.id === id ? { ...r, delivered: true } : r)));
  };

  const addInventoryItem: StoreContextValue["addInventoryItem"] = async (item) => {
    if (!user) return "Not signed in.";

    let data;
    try {
      data = await api.addInventoryItem(item);
    } catch (err) {
      console.error("Failed to add inventory item", err);
      return errorMessage(err, "Failed to add item.");
    }

    setInventory((prev) =>
      [
        ...prev,
        {
          id: data.id,
          name: data.name,
          category: data.category as InventoryItem["category"],
          supplierId: data.supplier_id ?? "",
          unit: data.unit,
          quantity: Number(data.quantity),
          par: Number(data.par),
          reorderPoint: Number(data.reorder_point),
          unitCost: Number(data.unit_cost),
        },
      ].sort((a, b) => a.name.localeCompare(b.name)),
    );
    return null;
  };

  const updateInventoryItem: StoreContextValue["updateInventoryItem"] = async (id, patch) => {
    try {
      await api.updateInventoryItem(id, patch);
    } catch (err) {
      console.error("Failed to update inventory item", err);
      return errorMessage(err, "Failed to update item.");
    }

    setInventory((prev) => prev.map((i) => (i.id === id ? { ...patch, id } : i)));
    return null;
  };

  const deleteInventoryItem: StoreContextValue["deleteInventoryItem"] = async (id) => {
    try {
      await api.deleteInventoryItem(id);
    } catch (err) {
      console.error("Failed to delete inventory item", err);
      return errorMessage(err, "Failed to delete item.");
    }

    // Deleting an item cascades to its purchase records on the backend.
    setInventory((prev) => prev.filter((i) => i.id !== id));
    setPurchaseHistory((prev) => prev.filter((r) => r.itemId !== id));
    return null;
  };

  const activatePromotion: StoreContextValue["activatePromotion"] = async (id) => {
    try {
      await api.activatePromotion(id);
    } catch (err) {
      console.error("Failed to activate promotion", err);
      return;
    }
    setPromotions((prev) => prev.map((p) => (p.id === id ? { ...p, status: "Active" } : p)));
  };

  return (
    <StoreContext.Provider
      value={{
        loading,
        inventory,
        suppliers,
        purchaseHistory,
        customers,
        promotions,
        submitOrder,
        markDelivered,
        addInventoryItem,
        updateInventoryItem,
        deleteInventoryItem,
        activatePromotion,
      }}
    >
      {children}
    </StoreContext.Provider>
  );
}
