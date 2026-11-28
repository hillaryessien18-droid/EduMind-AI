from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    provider_display = serializers.CharField(source="get_provider_display", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "reference", "course", "course_title", "provider", "provider_display", "status",
            "amount", "currency", "payer_name", "review_note", "paid_at", "created_at",
        ]
        read_only_fields = fields


class CheckoutSerializer(serializers.Serializer):
    course = serializers.IntegerField()
    provider = serializers.ChoiceField(choices=Payment.Provider.choices)


class BankTransferProofSerializer(serializers.ModelSerializer):
    payer_name = serializers.CharField(max_length=120)

    class Meta:
        model = Payment
        fields = ["payer_name", "proof"]
