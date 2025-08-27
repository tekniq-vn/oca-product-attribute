# Copyright (C) 2024 Cetmix OÜ
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
import logging
_logger = logging.getLogger(__name__)


class LinkedRecordWizard(models.TransientModel):
    _name = "linked.record.wizard"
    _description = "Linked Record Wizard"

    linked_record_ref = fields.Reference(
            selection='_select_target_model',
        string="Linked Record",
    )

    @api.model
    def _select_target_model(self):
        #if self.env.context.get("default_linked_model"):
        #    model_name = self.env.context.get("default_linked_model")
        #    _logger.info(model_name)
        #    model = self.env["ir.model"]._get(model_name)
        #    return [(model_name, model.name)]
        #else:
        #    return []
        return [(model.model, model.name) for model in self.env['ir.model'].sudo().search([])]

    @api.model
    def default_get(self, fields):
        result = super(LinkedRecordWizard, self).default_get(fields)
        product_attribute_id = self._context.get("active_id")
        if not product_attribute_id or 'linked_record_ref' not in fields:
            return result
        product_attribute = self.env["product.attribute"].browse(product_attribute_id)
        res = self.env[product_attribute.linked_model_id.model].search([], limit=1)
        if res:
            result['linked_record_ref'] = '%s,%s' % (product_attribute.linked_model_id.model, res.id)
        return result

    def action_save_linked_record(self):
        """
        Action to save the linked record
        """
        if self.env.context.get("create_attribute_value"):
            product_attribute = self.env["product.attribute"].browse(
                self._context.get("active_id")
            )
            record_ref = self.linked_record_ref
            self.env["product.attribute.value"].create(
                [
                    {
                        "model": record_ref._name,
                        "res_id": record_ref.id,
                        "name": record_ref[product_attribute.linked_field_id.name],
                        "attribute_id": product_attribute.id,
                    }
                ]
            )
        else:
            product_attribute_value = self.env["product.attribute.value"].browse(
                self._context.get("active_id")
            )
            product_attribute_value.write(
                {
                    "model": self.linked_record_ref._name,
                    "res_id": self.linked_record_ref.id,
                    "name": self.linked_record_ref[
                        product_attribute_value.attribute_id.linked_field_id.name
                    ],
                }
            )
