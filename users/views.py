from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from .forms import CreationForm

User = get_user_model()


def signup(request):
    """Регистрация нового пользователя."""
    form = CreationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'users/signup.html', {'form': form})


def profile(request, username):
    """Страница профиля пользователя."""
    from django.shortcuts import get_object_or_404
    from django.core.paginator import Paginator
    from consumers.models import Consumer, Consumption
    
    user = get_object_or_404(User, username=username)
    
    # Получаем потребителя, связанного с пользователем
    try:
        consumer = user.consumer
        consumptions = Consumption.objects.filter(
            contract__consumer=consumer
        ).select_related('contract', 'contract__tariff').order_by('-period_end')
        
        paginator = Paginator(consumptions, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
    except Consumer.DoesNotExist:
        consumer = None
        page_obj = None
    
    context = {
        'profile_user': user,
        'consumer': consumer,
        'page_obj': page_obj,
    }
    return render(request, 'users/profile.html', context)


from django.contrib.auth.decorators import login_required


@login_required
def profile_edit(request):
    """Редактирование профиля."""
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.username = request.POST.get('username', '')
        user.email = request.POST.get('email', '')
        user.save()
        return redirect('users:profile', username=user.username)
    
    return render(request, 'users/profile_edit.html')

