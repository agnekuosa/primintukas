from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Reminder, Category
from .forms import ReminderForm, CategoryForm


#VARTOTOJŲ VALDYMAS

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Sveiki atvykę, {user.username}!")
            return redirect('reminder_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


#KATEGORIJŲ VALDYMAS


@login_required
def category_detail(request, category_id):
    category = get_object_or_404(
        Category,
        Q(id=category_id) & (Q(owner=request.user) | Q(shared_with=request.user))
    )

    reminders = Reminder.objects.filter(category=category).order_by('is_completed', 'due_date')

    return render(request, 'reminders/category_detail.html', {
        'category': category,
        'reminders': reminders
    })


@login_required
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id, owner=request.user)
    if request.method == 'POST':
        category.delete()
        messages.success(request, "Kategorija pašalinta.")
        return redirect('reminder_list')
    return render(request, 'reminders/category_confirm_delete.html', {'category': category})


@login_required
def share_category(request, category_id):
    category = get_object_or_404(Category, id=category_id, owner=request.user)
    if request.method == 'POST':
        username_to_share = request.POST.get('username')
        try:
            user_to_share = User.objects.get(username=username_to_share)
            if user_to_share == request.user:
                messages.warning(request, "Su savimi bendrinti nereikia.")
            else:
                category.shared_with.add(user_to_share)
                messages.success(request, f"Prieiga suteikta vartotojui {username_to_share}!")
        except User.DoesNotExist:
            messages.error(request, f"Vartotojas '{username_to_share}' neegzistuoja.")
    return redirect('category_detail', category_id=category.id)


# Valdymas

@login_required
def create_reminder(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    if request.method == 'POST':
        form = ReminderForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.category = category
            reminder.created_by = request.user
            reminder.save()
            return redirect('category_detail', category_id=category.id)
        else:
            print(form.errors)
    else:
        form = ReminderForm(user=request.user)

    return render(request, 'reminders/reminder_form.html', {'form': form, 'category': category})


@login_required
def edit_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)

    if reminder.created_by != request.user and reminder.category.owner != request.user:
        messages.error(request, "Neturite teisės redaguoti šios užduoties.")
        return redirect('category_detail', category_id=reminder.category.id)

    if request.method == 'POST':
        form = ReminderForm(request.POST, request.FILES, instance=reminder, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Užduotis atnaujinta.")
            return redirect('category_detail', category_id=reminder.category.id)
    else:
        form = ReminderForm(instance=reminder, user=request.user)

    return render(request, 'reminders/reminder_form.html', {
        'form': form,
        'reminder': reminder,
        'is_edit': True
    })


@login_required
def delete_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)
    cat_id = reminder.category.id
    if reminder.created_by == request.user or reminder.category.owner == request.user:
        reminder.delete()
        messages.success(request, "Užduotis ištrinta.")
    else:
        messages.error(request, "Neturite teisės trinti šios užduoties.")

    return redirect('category_detail', category_id=cat_id)


@login_required
def complete_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)
    reminder.is_completed = not reminder.is_completed
    reminder.save()
    return redirect('category_detail', category_id=reminder.category.id)


@login_required
def reminder_detail(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)
    return render(request, 'reminders/reminder_detail.html', {'reminder': reminder})

@login_required
def create_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.owner = request.user
            category.save()
            messages.success(request, "Nauja kategorija sukurta!")
            return redirect('reminder_list')
    else:
        form = CategoryForm()
    return render(request, 'reminders/category_form.html', {'form': form})


@login_required
def complete_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk)

    if request.method == 'POST':
        note = request.POST.get('completion_note', '')
        reminder.is_completed = True
        reminder.completion_note = note
        reminder.save()
        messages.success(request, f"Užduotis '{reminder.title}' užbaigta!")
    else:
        reminder.is_completed = not reminder.is_completed
        if not reminder.is_completed:
            reminder.completion_note = ""
        reminder.save()

    return redirect('category_detail', category_id=reminder.category.id)


@login_required
def reminder_list(request):
    query = request.GET.get('search')

    categories = Category.objects.filter(
        Q(owner=request.user) | Q(shared_with=request.user)
    ).distinct()

    search_results = None
    if query:
        search_results = Reminder.objects.filter(
            Q(category__in=categories) &
            (Q(title__icontains=query) | Q(description__icontains=query))
        ).distinct()
    has_shared = categories.filter(shared_with=request.user).exclude(owner=request.user).exists()

    return render(request, 'reminders/list.html', {
        'categories': categories,
        'search_results': search_results,
        'query': query,
        'has_shared': has_shared
    })