from dataclasses import dataclass


@dataclass(frozen=True)
class QuoteField:
    label: str
    required: bool = False
    options: tuple[str, ...] = ()
    kind: str = "text"
    max_length: int = 160
    placeholder: str = ""


YES_NO = ("Yes", "No", "Not sure")
HOME_SIZES = ("Single Room", "1 BHK", "2 BHK", "3 BHK", "4 BHK or Larger", "Independent House", "Other")

SERVICE_FIELDS = {
    "Home Shifting": ("property_size", "pickup_floor", "pickup_lift", "destination_floor",
                      "destination_lift", "packing_assistance", "large_items"),
    "Office Relocation": ("office_size", "office_items", "pickup_floor", "pickup_lift",
                          "destination_floor", "destination_lift", "moving_hours"),
    "Commercial Moving": ("premises_type", "commercial_items", "item_count_estimate",
                          "pickup_loading_access", "delivery_loading_access", "pickup_window"),
    "Industrial Relocation": ("equipment_description", "unit_count", "unit_weight", "largest_unit_dimensions",
                              "pickup_loading_access", "delivery_loading_access", "special_handling"),
    "Car Transportation": ("car_make_model", "car_running", "vehicle_instructions"),
    "Bike Transportation": ("two_wheeler_type", "bike_make_model", "two_wheeler_running", "accessories"),
    "Parcel & Courier Services": ("parcel_contents", "parcel_count", "largest_parcel_dimensions",
                                  "total_weight", "fragile_items"),
    "Part Load Transfers": ("items_to_move", "item_count", "largest_item_dimensions",
                            "total_weight", "packing_assistance"),
    "Pan India Relocation": ("load_type", "preferred_delivery_date"),
}
LOAD_TYPES = tuple(service for service in SERVICE_FIELDS if service != "Pan India Relocation") + ("Other Requirements",)
DIMENSIONS = "For example, 60 × 40 × 35 or Not sure"
ESTIMATE = "Enter an estimate or Not sure"

QUOTE_FIELDS = {
    "load_type": QuoteField("Load Type", required=True, options=LOAD_TYPES),
    "preferred_delivery_date": QuoteField("Preferred Delivery Date", kind="date"),
    "property_size": QuoteField("Home Size", required=True, options=HOME_SIZES),
    "office_size": QuoteField("Office Size or Number of Workstations", required=True, placeholder="For example, 15 workstations"),
    "office_items": QuoteField("Furniture and Equipment to Move"),
    "pickup_floor": QuoteField("Pickup Floor", max_length=24, placeholder="For example, ground floor"),
    "pickup_lift": QuoteField("Pickup Lift Availability", options=YES_NO),
    "destination_floor": QuoteField("Delivery Floor", max_length=24, placeholder="For example, second floor"),
    "destination_lift": QuoteField("Delivery Lift Availability", options=YES_NO),
    "moving_hours": QuoteField("Preferred Moving Hours", placeholder="For example, after 6 pm"),
    "premises_type": QuoteField("Business Premises Type", required=True, placeholder="For example, retail shop or showroom"),
    "commercial_items": QuoteField("Inventory or Equipment to Move", required=True),
    "item_count_estimate": QuoteField("Approximate Number of Items or Boxes", placeholder=ESTIMATE),
    "equipment_description": QuoteField("Equipment or Materials to Move", required=True),
    "unit_count": QuoteField("Number of Units", placeholder=ESTIMATE),
    "unit_weight": QuoteField("Approximate Weight per Unit (kg)", placeholder=ESTIMATE),
    "largest_unit_dimensions": QuoteField("Largest Unit Dimensions (L × W × H in cm)", placeholder=DIMENSIONS),
    "pickup_loading_access": QuoteField("Pickup Loading Access", placeholder="For example, street parking or loading bay"),
    "delivery_loading_access": QuoteField("Delivery Loading Access", placeholder="For example, street parking or loading bay"),
    "pickup_window": QuoteField("Business Hours or Preferred Pickup Window"),
    "special_handling": QuoteField("Lifting or Special Handling Requirements"),
    "car_make_model": QuoteField("Car Make and Model", required=True),
    "car_running": QuoteField("Is the Car Running?", options=YES_NO),
    "vehicle_instructions": QuoteField("Special Pickup or Delivery Instructions"),
    "two_wheeler_type": QuoteField("Two-Wheeler Type", required=True, options=("Motorcycle", "Scooter", "Other two-wheeler")),
    "bike_make_model": QuoteField("Make and Model", required=True),
    "two_wheeler_running": QuoteField("Is the Two-Wheeler Running?", options=YES_NO),
    "accessories": QuoteField("Accessories to Transport"),
    "parcel_contents": QuoteField("Parcel Contents", required=True),
    "parcel_count": QuoteField("Number of Parcels", required=True, kind="number", max_length=12),
    "largest_parcel_dimensions": QuoteField("Largest Parcel Dimensions (L × W × H in cm)", placeholder=DIMENSIONS),
    "fragile_items": QuoteField("Fragile Items", options=YES_NO),
    "items_to_move": QuoteField("Items to Move", required=True),
    "item_count": QuoteField("Number of Items or Boxes", placeholder=ESTIMATE),
    "largest_item_dimensions": QuoteField("Largest Item Dimensions (L × W × H in cm)", placeholder=DIMENSIONS),
    "total_weight": QuoteField("Estimated Total Weight (kg)", placeholder=ESTIMATE),
    "packing_assistance": QuoteField("Packing Assistance Required", options=YES_NO),
    "large_items": QuoteField("Large or Fragile Items"),
}


def fields_for_service(service, load_type=""):
    fields = SERVICE_FIELDS.get(service, ())
    if service == "Pan India Relocation" and load_type in LOAD_TYPES:
        fields += SERVICE_FIELDS.get(load_type, ())
    return fields
