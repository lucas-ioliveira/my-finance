from datetime import date, timedelta
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.db.models import Sum


from dateutil.relativedelta import relativedelta

from wallet.models import Expense


class ExpenseRepository:
    @staticmethod
    def get_all(user):
        return Expense.objects.filter(user=user, active=True)

    @staticmethod
    def get_all_by_search(user, search):
        return Expense.objects.filter(user=user, active=True, description__icontains=search)

    @staticmethod
    def get_all_status():
        return Expense.STATUS_CHOICES

    @staticmethod
    def get_by_filters(filter_type, initial_date, final_date, user):
        base = Expense.objects.filter(user=user, active=True)
        if filter_type == 'payment_date' and initial_date and final_date:
            return base.filter(payment_date__range=[initial_date, final_date])
        elif filter_type == 'due_date' and initial_date and final_date:
            return base.filter(due_date__range=[initial_date, final_date])
        elif filter_type == 'todos' and initial_date and final_date:
            return base.filter(
                Q(payment_date__range=(initial_date, final_date))
                | Q(due_date__range=(initial_date, final_date))
            )

        return base

    @staticmethod
    def create(user, description, notes, amount, category_id, due_date, payment_date, payment_method, receipt, repeat, status):

        for i in range(repeat):
            expense = Expense(
                user=user,
                description=description,
                notes=notes,
                amount=amount,
                category_id=category_id,
                due_date=due_date,
                payment_date=payment_date,
                payment_method=payment_method,
                receipt=receipt,
                status=status
            )
            expense.save()
            due_date += relativedelta(months=1)

    @staticmethod
    def update(expense_id, user, description, notes, amount, category, payment_date, due_date, payment_method, receipt, status):
        expense = get_object_or_404(Expense, id=expense_id, user=user)
        expense.description = description
        expense.notes = notes
        expense.amount = amount
        expense.category_id = category
        expense.payment_date = payment_date
        expense.due_date = due_date
        expense.payment_method = payment_method
        if receipt:
            expense.receipt = receipt
        expense.status = status
        expense.save()

    @staticmethod
    def delete(expense_id, user, active):
        expense = get_object_or_404(Expense, id=expense_id, user=user)
        expense.active = active
        expense.save()

    @staticmethod
    def clone(expense_id, user):
        expense = get_object_or_404(Expense, id=expense_id, user=user)
        expense.pk = None
        expense.save()

    @staticmethod
    def get_total_value(user, first_day, last_day):
        return Expense.objects.filter(
            user=user, active=True,
            due_date__gte=first_day, due_date__lte=last_day
        ).aggregate(total_expenses=Sum('amount'))['total_expenses'] or 0

    @staticmethod
    def get_by_filters_for_the_report(**filters):
        return Expense.objects.filter(**filters)
    
    @staticmethod
    def get_expenses_by_category(user, first_day, last_day):
        return Expense.objects.filter(
            user=user, 
            active=True,
            due_date__gte=first_day, 
            due_date__lte=last_day
        ).values('category__name').annotate(total=Sum('amount')).order_by('-total')
    
    @staticmethod
    def get_by_id(expense_id, user):
        return get_object_or_404(Expense, id=expense_id, user=user)

    @staticmethod
    def mark_as_paid(expense_id, user):
        expense = get_object_or_404(Expense, id=expense_id, user=user, active=True)
        expense.status = 'Pago'
        if not expense.payment_date:
            expense.payment_date = date.today()
        expense.save()
        return expense

    @staticmethod
    def mark_overdue_expenses(user):
        return Expense.objects.filter(
            user=user,
            active=True,
            status='Pendente',
            due_date__lt=date.today(),
        ).update(status='Atrasado')

    @staticmethod
    def get_due_alerts(user, days=7):
        today = date.today()
        limit_date = today + timedelta(days=days)
        base = Expense.objects.filter(user=user, active=True).select_related('category')
        overdue = base.filter(status='Atrasado').order_by('due_date')
        upcoming = base.filter(
            status='Pendente',
            due_date__gte=today,
            due_date__lte=limit_date,
        ).order_by('due_date')
        return overdue, upcoming
