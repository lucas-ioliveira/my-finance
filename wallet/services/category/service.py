from django.core.paginator import Paginator

from common.utils.generics import Generics
from wallet.repositories.category.repository import CategoryRepository


class CategoryService:

    @staticmethod
    def get_all(request):
        user = request.user
        search = (request.GET.get('search') or '').strip()
        page = request.GET.get('page')
        if search:
            queryset = CategoryRepository.get_all_by_search(user, search)
        else:
            queryset = CategoryRepository.get_all(user)

        paginator = Paginator(queryset, 15)
        return paginator.get_page(page)

    @staticmethod
    def get_listing_context(request):
        user = request.user
        search = (request.GET.get('search') or '').strip()
        page = request.GET.get('page')
        if search:
            queryset = CategoryRepository.get_all_by_search(user, search)
        else:
            queryset = CategoryRepository.get_all(user)

        total_count = queryset.count()
        paginator = Paginator(queryset, 15)
        return {
            'categories': paginator.get_page(page),
            'total_count': total_count,
            'current_search': search,
            'has_filters': bool(search),
            'query_params': Generics.build_query_params(request),
        }

    @staticmethod
    def create(request):
        user = request.user
        name = request.POST.get('name')
        description = request.POST.get('description')
        CategoryRepository.create(user, name, description)

    @staticmethod
    def update(request, category_id):
        name = request.POST.get('name_edit')
        description = request.POST.get('description_edit')
        CategoryRepository.update(category_id, request.user, name, description)

    @staticmethod
    def delete(category_id, user):
        active = False
        CategoryRepository.delete(category_id, user, active)
