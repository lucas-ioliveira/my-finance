from wallet.repositories.expense.repository import ExpenseRepository


def due_alerts(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        return {}

    ExpenseRepository.mark_overdue_expenses(request.user)
    overdue_qs, upcoming_qs = ExpenseRepository.get_due_alerts(request.user, days=7)

    overdue_list = list(overdue_qs[:10])
    upcoming_list = list(upcoming_qs[:10])
    overdue_count = overdue_qs.count()
    upcoming_count = upcoming_qs.count()

    return {
        'alert_overdue_list': overdue_list,
        'alert_upcoming_list': upcoming_list,
        'alert_overdue_count': overdue_count,
        'alert_upcoming_count': upcoming_count,
        'alert_total_count': overdue_count + upcoming_count,
    }
