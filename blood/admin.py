from django.contrib import admin
from .models import BloodRequest, Stock


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('bloodgroup', 'unit')
    list_editable = ('unit',)
    ordering = ('bloodgroup',)


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = (
        'patient_name',
        'bloodgroup',
        'unit',
        'status',
        'request_by_patient',
        'request_by_donor',
        'date',
    )
    list_filter = ('status', 'bloodgroup', 'date')
    search_fields = ('patient_name', 'reason')
