"""Admin configuration for prescriptions app."""

from django.contrib import admin
from .models import PatientRecord, Prescription, PrescriptionItem, Dispensation


@admin.register(PatientRecord)
class PatientRecordAdmin(admin.ModelAdmin):
    list_display = [
        "last_name", "first_name", "date_of_birth",
        "gender", "phone", "insurance_provider",
    ]
    list_filter = ["gender"]
    search_fields = ["first_name", "last_name", "phone", "email", "insurance_id"]
    readonly_fields = ["created_at", "updated_at"]


class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 1
    raw_id_fields = ["medicine"]
    fields = [
        "medicine", "dosage", "quantity_prescribed",
        "quantity_dispensed", "refills_allowed", "refills_used",
        "substitution_allowed", "is_dispensed",
    ]
    readonly_fields = ["quantity_dispensed", "is_dispensed"]


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = [
        "prescription_number", "patient", "prescriber_name",
        "date_prescribed", "valid_until", "status",
    ]
    list_filter = ["status"]
    search_fields = [
        "prescription_number", "patient__first_name",
        "patient__last_name", "prescriber_name",
    ]
    raw_id_fields = ["patient", "verified_by", "created_by"]
    readonly_fields = ["date_received", "verified_at", "created_at", "updated_at"]
    date_hierarchy = "date_prescribed"
    inlines = [PrescriptionItemInline]


@admin.register(PrescriptionItem)
class PrescriptionItemAdmin(admin.ModelAdmin):
    list_display = [
        "prescription", "medicine", "dosage",
        "quantity_prescribed", "quantity_dispensed", "is_dispensed",
    ]
    list_filter = ["is_dispensed"]
    search_fields = ["prescription__prescription_number", "medicine__name"]
    raw_id_fields = ["prescription", "medicine"]


@admin.register(Dispensation)
class DispensationAdmin(admin.ModelAdmin):
    list_display = [
        "prescription_item", "batch", "quantity",
        "dispensed_by", "counseling_provided", "dispensed_at",
    ]
    list_filter = ["counseling_provided"]
    search_fields = [
        "prescription_item__prescription__prescription_number",
        "batch__batch_number",
    ]
    raw_id_fields = ["prescription_item", "batch", "dispensed_by", "verified_by"]
    readonly_fields = ["dispensed_at"]
