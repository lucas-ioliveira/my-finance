from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.http import FileResponse

from datetime import datetime

from common.utils.generics import Generics
from wallet.repositories.expense.repository import ExpenseRepository


class ExpenseService:

    @staticmethod
    def _build_filtered_queryset(request):
        user = request.user
        search = (request.GET.get('search') or '').strip()
        status_filter = (request.GET.get('status') or '').strip()
        date_filter = request.GET.get('date_filter')
        month_param = (request.GET.get('month') or '').strip()

        if date_filter:
            filter_type = request.GET.get('filter_type')
            initial_date = request.GET.get('initial_date')
            final_date = request.GET.get('final_date')
            queryset = ExpenseRepository.get_by_filters(filter_type, initial_date, final_date, user)
        else:
            queryset = ExpenseRepository.get_all(user)

        queryset = queryset.select_related('category')

        if search:
            queryset = queryset.filter(description__icontains=search)

        if status_filter and status_filter != 'todos':
            queryset = queryset.filter(status=status_filter)

        month_nav = Generics.parse_month_navigation(month_param)
        if not date_filter and month_nav['year'] and month_nav['month']:
            queryset = queryset.filter(due_date__year=month_nav['year'], due_date__month=month_nav['month'])

        return queryset, month_nav

    @staticmethod
    def get_all(request):
        page = request.GET.get('page')
        queryset, _ = ExpenseService._build_filtered_queryset(request)
        paginator = Paginator(queryset, 15)
        return paginator.get_page(page)

    @staticmethod
    def get_listing_context(request):
        page = request.GET.get('page')
        queryset, month_nav = ExpenseService._build_filtered_queryset(request)

        agg = queryset.aggregate(
            total=Sum('amount'),
            paid=Sum('amount', filter=Q(status='Pago')),
            pending=Sum('amount', filter=Q(status='Pendente')),
            overdue=Sum('amount', filter=Q(status='Atrasado')),
        )
        summary = {
            'total': agg['total'] or 0,
            'paid': agg['paid'] or 0,
            'pending': agg['pending'] or 0,
            'overdue': agg['overdue'] or 0,
            'count': queryset.count(),
        }

        paginator = Paginator(queryset, 15)
        page_obj = paginator.get_page(page)

        search = (request.GET.get('search') or '').strip()
        status_filter = (request.GET.get('status') or '').strip()
        date_filter = request.GET.get('date_filter')

        return {
            'expense': page_obj,
            'summary': summary,
            'current_search': search,
            'current_status': status_filter,
            'has_filters': bool(search or status_filter or date_filter or month_nav['current_month']),
            'query_params': Generics.build_query_params(request),
            'query_params_no_status': Generics.build_query_params(request, exclude=('page', 'status')),
            'query_params_no_month': Generics.build_query_params(request, exclude=('page', 'month', 'date_filter', 'filter_type', 'initial_date', 'final_date')),
            **month_nav,
        }

    @staticmethod
    def create(request):
        user = request.user
        description = request.POST.get('descricao')
        notes = request.POST.get('observacao')
        category_id = request.POST.get('categoria')
        payment_method = request.POST.get('forma_pagamento')
        receipt = request.FILES.get('file')
        status = request.POST.get('status')

        try:
            amount = float(request.POST.get('valor').replace(',', '.'))
        except (ValueError, AttributeError):
            raise Exception('Informe um valor válido para a despesa.')

        try:
            due_date = datetime.strptime(request.POST.get('data_vencimento'), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise Exception('Informe uma data de vencimento válida.')

        payment_date = request.POST.get('data_pagamento')
        if payment_date:
            try:
                payment_date = datetime.strptime(payment_date, "%Y-%m-%d").date()
            except ValueError:
                raise Exception('Informe uma data de pagamento válida.')

        else:
            payment_date = None

        repeat = request.POST.get('repeat')
        try:
            repeat = int(repeat)
        except (ValueError, TypeError):
            repeat = 1

        ExpenseRepository.create(user, description, notes, amount, category_id, due_date, payment_date, payment_method, receipt, repeat, status)

    @staticmethod
    def update(request, expense_id):
        description = request.POST.get('descricao_edit')
        notes = request.POST.get('observacao_edit')
        valor_edit = request.POST.get('valor_edit')
        amount = float(valor_edit.replace(',', '.'))
        category = request.POST.get('categoria_edit')
        if request.POST.get('data_pagamento_edit'):
            payment_date = request.POST.get('data_pagamento_edit')
        else:
            payment_date = None
        due_date = request.POST.get('data_vencimento_edit')
        payment_method = request.POST.get('forma_pagamento_edit')
        receipt = request.FILES.get('file_edit')
        status = request.POST.get('status_edit')

        ExpenseRepository.update(expense_id, request.user, description, notes, amount, category, payment_date, due_date, payment_method, receipt, status)

    @staticmethod
    def delete(expense_id, user):
        active = False
        ExpenseRepository.delete(expense_id, user, active)

    @staticmethod
    def download_receipt(request, expense_id):
        expense = ExpenseRepository.get_by_id(expense_id, request.user)

        if not expense.receipt:
            return

        file = expense.receipt.open("rb")

        return FileResponse(
            file,
            as_attachment=False,
            filename=expense.receipt.name.split("/")[-1]
        )
