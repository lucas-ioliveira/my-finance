import os
import uuid
from datetime import datetime
from dateutil.relativedelta import relativedelta


MONTH_NAMES_PT = {
    1: 'Janeiro',
    2: 'Fevereiro',
    3: 'Março',
    4: 'Abril',
    5: 'Maio',
    6: 'Junho',
    7: 'Julho',
    8: 'Agosto',
    9: 'Setembro',
    10: 'Outubro',
    11: 'Novembro',
    12: 'Dezembro',
}


class Generics:

    @staticmethod
    def get_expense_receipt_path_advanced(instance, filename):
        ext = os.path.splitext(filename)[1]
        new_filename = f"{uuid.uuid4()}{ext}"
        now = datetime.now()
        year = now.strftime('%Y')
        month = now.strftime('%m')
        return f'receipts/user_{instance.user.id}/{year}/{month}/{new_filename}'

    @staticmethod
    def parse_month_navigation(month_str):
        today = datetime.now().replace(day=1)
        today_month = today.strftime('%Y-%m')
        if month_str:
            try:
                current = datetime.strptime(month_str, '%Y-%m')
                prev_month = (current - relativedelta(months=1)).strftime('%Y-%m')
                next_month = (current + relativedelta(months=1)).strftime('%Y-%m')
                label = f"{MONTH_NAMES_PT[current.month]} {current.year}"
                return {
                    'year': current.year,
                    'month': current.month,
                    'current_month': month_str,
                    'month_label': label,
                    'prev_month': prev_month,
                    'next_month': next_month,
                    'today_month': today_month,
                }
            except ValueError:
                pass

        return {
            'year': None,
            'month': None,
            'current_month': '',
            'month_label': 'Todos os períodos',
            'prev_month': (today - relativedelta(months=1)).strftime('%Y-%m'),
            'next_month': (today + relativedelta(months=1)).strftime('%Y-%m'),
            'today_month': today_month,
        }

    @staticmethod
    def build_query_params(request, exclude=('page',)):
        params = request.GET.copy()
        for key in exclude:
            params.pop(key, None)
        return params.urlencode()
