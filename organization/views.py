from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Department
from .serializers import DepartmentSerializer, DepartmentDetailSerializer, EmployeeSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        depth_param = self.request.query_params.get('depth', 1)
        try:
            depth = int(depth_param)
        except ValueError:
            depth = 1
        depth = max(1, min(depth, 5))
        context['depth'] = depth

        include_employees = self.request.query_params.get('include_employees', 'true')
        context['include_employees'] = include_employees.lower() == 'true'

        return context
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DepartmentDetailSerializer
        return DepartmentSerializer
    
    @action(detail=True, methods=['get', 'post'], url_path='employees')
    def employees(self, request, pk=None):
        department = self.get_object()
        
        if request.method == 'GET':
            employees = department.employees.all()
            serializer = EmployeeSerializer(employees, many=True)
            return Response(serializer.data)
        
        elif request.method == 'POST':
            serializer = EmployeeSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(department=department)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def destroy(self, request, *args, **kwargs):
        department = self.get_object()
        mode = request.query_params.get('mode')
        reassign_to = request.query_params.get('reassign_to_department_id')
        
        if not mode:
            return Response(
                {'error': 'Parameter "mode" is required (cascade or reassign)'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if mode == 'cascade':
            department.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        
        elif mode == 'reassign':
            if not reassign_to:
                return Response(
                    {'error': 'reassign_to_department_id is required for reassign mode'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                new_department = Department.objects.get(id=reassign_to)
            except Department.DoesNotExist:
                return Response(
                    {'error': f'Department with id={reassign_to} does not exist'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if new_department.id == department.id:
                return Response(
                    {'error': 'Cannot reassign employees to the same department being deleted'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if department.is_ancestor_of(new_department):
                return Response(
                    {'error': 'Cannot reassign employees to a child department (would create orphaned data)'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            department.employees.update(department=new_department)
            
            department.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        
        else:
            return Response(
                {'error': 'mode must be "cascade" or "reassign"'},
                status=status.HTTP_400_BAD_REQUEST
            )