from urllib.parse import quote

from rest_framework import serializers


class BookingRequestSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=80)
    last_name = serializers.CharField(max_length=80, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=40)
    email = serializers.EmailField(required=False, allow_blank=True)
    package = serializers.CharField(max_length=160)
    preferred_start_date = serializers.DateField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True)

    def create_whatsapp_url(self):
        data = self.validated_data
        message = (
            "Hello G1 Driving School! I would like to book a lesson.\n\n"
            f"Name: {data['first_name']} {data.get('last_name', '')}".strip()
            + f"\nPhone: {data['phone']}"
            + f"\nPackage: {data['package']}"
            + f"\nPreferred Start Date: {data.get('preferred_start_date') or 'Flexible'}"
            + f"\nNotes: {data.get('notes') or 'None'}"
        )
        return f"https://wa.me/2347069987257?text={quote(message)}"
