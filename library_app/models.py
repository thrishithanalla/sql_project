from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    branch = models.CharField(max_length=50)
    year = models.IntegerField()
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)

    def __str__(self):
        return f"{self.name} ({self.branch})"

    class Meta:
        db_table = 'students'

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    quantity = models.IntegerField(default=1)
    available_quantity = models.IntegerField(default=1)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'books'

class Issue(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.book.title}"

    class Meta:
        db_table = 'issues'

class Fine(models.Model):
    issue = models.OneToOneField(Issue, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Fine for {self.issue}: {self.amount}"

    class Meta:
        db_table = 'fines'

class ActiveIssue(models.Model):
    id = models.IntegerField(primary_key=True)
    student_name = models.CharField(max_length=100)
    book_title = models.CharField(max_length=200)
    issue_date = models.DateField()
    due_date = models.DateField()

    class Meta:
        managed = False
        db_table = 'active_issues'

