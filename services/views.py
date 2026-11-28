from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Service
from .forms import ServiceForm

@login_required(login_url='login')
def home_view(request):
    """
    Home View:
    - Protected: only accessible to authenticated users; anonymous users redirected to Login.
    - Loads active services only (active=True checkbox checked).
    - Displays limited details for each service with a "Buy" button and a detail link.
    - Features a prominent "Create Service" button.
    """
    active_services = Service.objects.filter(active=True)
    total_active = active_services.count()
    total_all = Service.objects.count()

    context = {
        'services': active_services,
        'total_active': total_active,
        'total_all': total_all,
    }
    return render(request, 'services/home.html', context)


@login_required(login_url='login')
def service_list_view(request):
    """
    List view of services for full catalog and management (CRUD list).
    Shows both active and inactive services with status indicators.
    """
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all')

    services = Service.objects.all()

    if query:
        services = services.filter(name__icontains=query)

    if status_filter == 'active':
        services = services.filter(active=True)
    elif status_filter == 'inactive':
        services = services.filter(active=False)

    paginator = Paginator(services, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'total_count': services.count()
    }
    return render(request, 'services/service_list.html', context)


@login_required(login_url='login')
def service_detail_view(request, pk):
    """
    Single service view:
    - Displays complete service details, base price, tax, GST amount, total price, and image.
    - Has "Update" button to edit the service.
    - Has "Delete" button to delete the service.
    - Has "Buy" button to navigate to the Subscription page.
    """
    service = get_object_or_404(Service, pk=pk)
    return render(request, 'services/service_detail.html', {'service': service})


@login_required(login_url='login')
def service_create_view(request):
    """
    Create service view:
    - Accessible via "Create Service" button on home view.
    - Saves new service and redirects to service detail or home.
    """
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save()
            messages.success(request, f"Service '{service.name}' has been created successfully!")
            return redirect('service_detail', pk=service.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ServiceForm()

    return render(request, 'services/service_form.html', {
        'form': form,
        'action_title': 'Create Service',
        'submit_btn_text': 'Create Service'
    })


@login_required(login_url='login')
def service_update_view(request, pk):
    """
    Update/edit service view:
    - Accessible via "Update" button in Single service view.
    - Updates service fields and redirects back to Single service view.
    """
    service = get_object_or_404(Service, pk=pk)

    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            service = form.save()
            messages.success(request, f"Service '{service.name}' updated successfully!")
            return redirect('service_detail', pk=service.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ServiceForm(instance=service)

    return render(request, 'services/service_form.html', {
        'form': form,
        'service': service,
        'action_title': f'Update Service: {service.name}',
        'submit_btn_text': 'Save Changes'
    })


@login_required(login_url='login')
def service_delete_view(request, pk):
    """
    Delete service view:
    - Accessible via "Delete" button in Single service view.
    - Shows confirmation and deletes upon POST.
    """
    service = get_object_or_404(Service, pk=pk)

    if request.method == 'POST':
        service_name = service.name
        service.delete()
        messages.success(request, f"Service '{service_name}' has been permanently deleted.")
        return redirect('home')

    return render(request, 'services/service_confirm_delete.html', {'service': service})
