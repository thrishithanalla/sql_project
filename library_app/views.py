from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import connection
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Student, Book, Issue, Fine, ActiveIssue
from .forms import StudentForm, BookForm, IssueForm

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

def student_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        try:
            student = Student.objects.get(email=email, phone=phone)
            request.session['student_id'] = student.id
            return redirect('student_dashboard')
        except Student.DoesNotExist:
            return render(request, 'student_login.html', {'error': 'Invalid credentials'})
    return render(request, 'student_login.html')

def student_logout(request):
    if 'student_id' in request.session:
        del request.session['student_id']
    return redirect('student_login')

def student_dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('student_login')
    
    student = get_object_or_404(Student, pk=student_id)
    # Get active issues for this student
    my_issues = Issue.objects.filter(student=student, return_date__isnull=True)
    # Get history
    history = Issue.objects.filter(student=student, return_date__isnull=False)
    
    return render(request, 'student_dashboard.html', {
        'student': student,
        'my_issues': my_issues,
        'history': history
    })

@login_required
def dashboard(request):
    total_books = Book.objects.aggregate(Sum('quantity'))['quantity__sum'] or 0
    total_students = Student.objects.count()
    issued_books = Issue.objects.filter(return_date__isnull=True).count()
    late_returns = Fine.objects.count() # Assuming fines are only for late returns
    
    # Most borrowed books
    popular_books = Issue.objects.values('book__title').annotate(count=Count('book')).order_by('-count')[:5]

    context = {
        'total_books': total_books,
        'total_students': total_students,
        'issued_books': issued_books,
        'late_returns': late_returns,
        'popular_books': popular_books
    }
    return render(request, 'dashboard.html', context)

@login_required
def student_list(request):
    query = request.GET.get('q')
    if query:
        students = Student.objects.filter(Q(name__icontains=query) | Q(email__icontains=query))
    else:
        students = Student.objects.all()
    return render(request, 'students.html', {'students': students})

@login_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('students')
    else:
        form = StudentForm()
    return render(request, 'student_form.html', {'form': form, 'title': 'Add Student'})

@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('students')
    else:
        form = StudentForm(instance=student)
    return render(request, 'student_form.html', {'form': form, 'title': 'Edit Student'})

@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    return redirect('students')

@login_required
def book_list(request):
    query = request.GET.get('q')
    if query:
        books = Book.objects.filter(title__icontains=query)
    else:
        books = Book.objects.all()
    return render(request, 'books.html', {'books': books})

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.available_quantity = book.quantity
            book.save()
            return redirect('books')
    else:
        form = BookForm()
    return render(request, 'book_form.html', {'form': form, 'title': 'Add Book'})

@login_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            # Logic to adjust available quantity if total quantity changes
            old_qty = Book.objects.get(pk=pk).quantity
            new_qty = form.cleaned_data['quantity']
            diff = new_qty - old_qty
            
            book = form.save(commit=False)
            book.available_quantity += diff
            book.save()
            return redirect('books')
    else:
        form = BookForm(instance=book)
    return render(request, 'book_form.html', {'form': form, 'title': 'Edit Book'})

@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    book.delete()
    return redirect('books')

@login_required
def issue_book(request):
    error = None
    if request.method == 'POST':
        form = IssueForm(request.POST)
        if form.is_valid():
            student = form.cleaned_data['student']
            book = form.cleaned_data['book']
            due_date = form.cleaned_data['due_date']
            
            try:
                # Call Stored Procedure
                with connection.cursor() as cursor:
                    cursor.callproc('issue_book', [student.id, book.id, due_date])
                return redirect('active_issues')
            except Exception as e:
                error = str(e)
                if "Book not available" in str(e):
                    error = "Book is not available!"
    else:
        form = IssueForm()
    return render(request, 'issue_book.html', {'form': form, 'error': error})

@login_required
def active_issues(request):
    # Demonstrate usage of View
    issues = ActiveIssue.objects.all()
    return render(request, 'active_issues.html', {'issues': issues})

@login_required
def return_book(request, issue_id):
    issue = get_object_or_404(Issue, pk=issue_id)
    if not issue.return_date:
        issue.return_date = timezone.now().date()
        issue.save()
        # Trigger 'calculate_fine_on_return' automatically runs in DB
        
        # Increase book availability
        book = issue.book
        book.available_quantity += 1
        book.save()
        
    return redirect('active_issues')
