from rest_framework import serializers
from .models import Department, Employee

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ['id', 'full_name', 'position', 'hired_at', 'created_at']


class DepartmentSerializer(serializers.ModelSerializer):
    parent_id = serializers.IntegerField(allow_null=True, required=False, default=None, write_only=True)
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'parent_id', 'created_at']
    
    def create(self, validated_data):
        parent_id = validated_data.pop('parent_id', None)

        if parent_id:
            try:
                parent = Department.objects.get(id=parent_id)
            except Department.DoesNotExist:
                raise serializers.ValidationError(
                    {"parent_id": f"The parent unit with id={parent_id} does not exist"}
                )
            validated_data['parent_id'] = parent  

        return super().create(validated_data)
        
    def update(self, instance, validated_data):
        parent_id = validated_data.pop('parent_id', None)

        if parent_id is not None:
            if parent_id == "":
                instance.parent_id = None
            else:
                try:
                    new_parent = Department.objects.get(id=parent_id)
                except Department.DoesNotExist:
                    raise serializers.ValidationError(
                        {"parent_id": f"The parent unit with id={parent_id} does not exist"}
                    )
                if new_parent == instance:
                    raise serializers.ValidationError(
                        "You cannot assign a unit as a parent to itself"
                    )
                if instance.is_ancestor_of(new_parent):
                    raise serializers.ValidationError(
                        "You cannot move a unit inside your subordinate"
                    )     
                instance.parent_id = new_parent

        instance.name = validated_data.get('name', instance.name)
        instance.save()
        return instance

class DepartmentDetailSerializer(serializers.ModelSerializer):
    employees = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent_id', 'created_at', 'employees', 'children']

    def get_employees(self, obj):
        include_employees = self.context.get('include_employees', True)

        if not include_employees:
            return []
        
        employees = obj.employees.all().order_by('full_name')
        return EmployeeSerializer(employees, many=True).data

    def get_children(self, obj):
        depth = self.context.get('depth', 1)

        if depth < 1:
            return []
        
        new_context = self.context.copy()
        new_context['depth'] = depth - 1
        
        return DepartmentDetailSerializer(
            obj.children.all(),
            many=True,
            context=new_context
        ).data