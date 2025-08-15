from flask import Blueprint

industrial_merchants_api = Blueprint('industrial_merchants', __name__, url_prefix='/daas/industrial_merchants')

from . import tag_info
industrial_merchants_api.register_blueprint(tag_info.api)

from . import strategic_emerging_industry
industrial_merchants_api.register_blueprint(strategic_emerging_industry.api)

from . import high_potential
industrial_merchants_api.register_blueprint(high_potential.api)

from . import offsite_office
industrial_merchants_api.register_blueprint(offsite_office.api)

from . import innovation_ability
industrial_merchants_api.register_blueprint(innovation_ability.api)

from . import industry_chain
industrial_merchants_api.register_blueprint(industry_chain.api)

from . import enterprise_portrait
industrial_merchants_api.register_blueprint(enterprise_portrait.api)

from . import potential_relocation
industrial_merchants_api.register_blueprint(potential_relocation.api)

from . import research_report
industrial_merchants_api.register_blueprint(research_report.api)

from . import  enterprise_events
industrial_merchants_api.register_blueprint(enterprise_events.api)
