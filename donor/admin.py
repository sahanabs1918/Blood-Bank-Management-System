from django.contrib import admin
from .models import BloodDonate, Donor


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('get_name', 'bloodgroup', 'gender', 'age', 'weight', 'mobile')
    list_filter = ('bloodgroup', 'gender')
    search_fields = ('user__first_name', 'user__last_name', 'mobile')
    fields = (
        'user',
        'profile_pic',
        'gender',
        'bloodgroup',
        'address',
        'mobile',
        'age',
        'weight',
    )


@admin.register(BloodDonate)
class BloodDonateAdmin(admin.ModelAdmin):
    list_display = ('donor', 'unit', 'disease', 'status', 'date')
    list_filter = ('status', 'date')
    search_fields = ('donor__user__first_name', 'donor__user__last_name')
