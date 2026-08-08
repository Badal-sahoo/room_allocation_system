from rest_framework import serializers
from .models import AllocationRequest,Allocation

class AllocationRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllocationRequest
        fields = '__all__'

class AllocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Allocation
        fields = '__all__'



class ExcelUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):

        if not value.name.endswith((".xlsx", ".xls")):
            raise serializers.ValidationError(
                "Only Excel files are allowed."
            )

        return value