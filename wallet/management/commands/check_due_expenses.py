import os
from datetime import date, timedelta

import requests
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from wallet.repositories.expense.repository import ExpenseRepository


class Command(BaseCommand):
    help = 'Atualiza despesas atrasadas e envia alertas de vencimento via ntfy.sh'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=int(os.getenv('NTFY_DAYS_AHEAD', 3)),
            help='Quantidade de dias futuros para alertar (padrão: 3)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Apenas exibe a mensagem no terminal sem enviar para o ntfy',
        )
        parser.add_argument(
            '--test',
            action='store_true',
            help='Envia uma notificação de teste imediata para validar o tópico ntfy',
        )

    def _send_ntfy(self, topic, title, message, priority='default', tags='moneybag', click_url=''):
        base_url = os.getenv('NTFY_URL', 'https://ntfy.sh').rstrip('/')
        headers = {
            'Title': title.encode('utf-8'),
            'Priority': priority,
            'Tags': tags,
        }
        if click_url:
            headers['Click'] = click_url

        response = requests.post(
            f'{base_url}/{topic}',
            data=message.encode('utf-8'),
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()

    def handle(self, *args, **options):
        topic = (os.getenv('NTFY_TOPIC') or '').strip()
        app_url = (os.getenv('NTFY_APP_URL') or '').rstrip('/')
        days_ahead = options['days']
        dry_run = options['dry_run']

        if not topic and not dry_run:
            self.stdout.write(
                self.style.WARNING('NTFY_TOPIC não configurado no .env. Nenhuma notificação enviada.')
            )
            return

        if options['test']:
            click_url = f'{app_url}/dashboard/' if app_url else ''
            msg = 'Notificações do MyFinance configuradas com sucesso!'
            if dry_run:
                self.stdout.write(f'[DRY-RUN] {msg}')
            else:
                self._send_ntfy(
                    topic=topic,
                    title='MyFinance - Teste de Notificacao',
                    message=msg,
                    priority='default',
                    tags='white_check_mark,moneybag',
                    click_url=click_url,
                )
                self.stdout.write(self.style.SUCCESS(f'Notificação de teste enviada para o tópico "{topic}".'))
            return

        today = date.today()
        limit_date = today + timedelta(days=days_ahead)

        for user in User.objects.filter(is_active=True):
            ExpenseRepository.mark_overdue_expenses(user)
            overdue_qs, upcoming_qs = ExpenseRepository.get_due_alerts(user, days=days_ahead)

            overdue_list = list(overdue_qs)
            due_today = [e for e in upcoming_qs if e.due_date == today]
            due_soon = [e for e in upcoming_qs if today < e.due_date <= limit_date]

            if not overdue_list and not due_today and not due_soon:
                continue

            lines = []
            if overdue_list:
                lines.append(f'Em atraso ({len(overdue_list)}):')
                for e in overdue_list[:5]:
                    lines.append(f'- {e.description}: R$ {e.amount:.2f} (venceu {e.due_date.strftime("%d/%m")})')

            if due_today:
                if lines:
                    lines.append('')
                lines.append(f'Vence hoje ({len(due_today)}):')
                for e in due_today[:5]:
                    lines.append(f'- {e.description}: R$ {e.amount:.2f}')

            if due_soon:
                if lines:
                    lines.append('')
                lines.append(f'Próximos {days_ahead} dias ({len(due_soon)}):')
                for e in due_soon[:5]:
                    lines.append(f'- {e.description}: R$ {e.amount:.2f} ({e.due_date.strftime("%d/%m")})')

            message = '\n'.join(lines)
            priority = 'high' if (overdue_list or due_today) else 'default'
            tags = 'rotating_light,moneybag' if overdue_list else 'calendar,moneybag'
            title = 'MyFinance - Alertas de Vencimento'
            click_url = f'{app_url}/wallet/expense/?status=Atrasado' if (app_url and overdue_list) else (f'{app_url}/wallet/expense/?status=Pendente' if app_url else '')

            if dry_run:
                self.stdout.write(f'[DRY-RUN] Usuário {user.username}:\n{message}\n')
            else:
                self._send_ntfy(
                    topic=topic,
                    title=title,
                    message=message,
                    priority=priority,
                    tags=tags,
                    click_url=click_url,
                )
                self.stdout.write(self.style.SUCCESS(f'Alerta enviado para {user.username} ({len(overdue_list)} atrasadas, {len(due_today)} hoje, {len(due_soon)} próximos dias).'))
