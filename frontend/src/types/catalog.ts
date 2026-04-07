export interface CatalogItem {
  id: string;
  square_item_id: string;
  name: string;
  description: string | null;
  category: string | null;
  available_for_delivery: boolean;
  image_url: string | null;
  synced_at: string;
}
