from flask import Request as _Request
from ..constants import exceptions

__all__ = ['Request']


class Request(_Request):

    @property
    def ip(self):
        return self.environ.get('HTTP_X_REAL_IP', self.remote_addr)

    @property
    def payload(self):
        if self.is_json:
            params = self.get_json()
        else:
            params = self.values.to_dict()
        return params

    @property
    def user_id(self):
        return self.headers.get('UserId')

    @property
    def company_id(self):
        return self.headers.get('CompanyId')

    @property
    def role_id(self):
        return self.headers.get('RoleId')

    @property
    def department_ids(self):
        department_ids = self.headers.get('DepartmentIds')
        if not department_ids:
            return []
        return department_ids.split(',')

    @property
    def individual_id(self):
        return self.headers.get('IndividualId')

    @property
    def is_canary(self):
        return self.headers.get('IsCanary', default=False, type=bool)

    @property
    def channel(self):
        return self.headers.get('Channel', default='', type=str)

    @property
    def x_channel(self):
        return self.headers.get('X-Channel', type=str)

    @property
    def x_app_version(self):
        return self.headers.get('X-App-Version', type=str)

    @property
    def pager(self):
        try:
            page = int(self.payload.get('page', 1))
            page_size = int(self.payload.get('page_size', 20))
        except ValueError:
            raise exceptions.ParamsError('page/page_size type error')
        if page <= 0:
            raise exceptions.ParamsError('page can not less or equal to 0')
        if page_size <= 0:
            raise exceptions.ParamsError('page_size can not less or equal to 0')
        return page, page_size
