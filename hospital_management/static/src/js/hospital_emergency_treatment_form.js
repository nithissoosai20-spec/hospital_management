/** @odoo-module **/

import { FormController } from "@web/views/form/form_controller";
import { formView } from "@web/views/form/form_view";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { onMounted, onWillUnmount } from "@odoo/owl";

export class EmergencyTreatmentFormController extends FormController {
    setup() {
        super.setup();
        this.actionService = useService("action");
        this._clockInterval = null;

        const updateTriageColor = () => {
            const sel = document.querySelector('.emg-triage-select select, select[id^="triage_level"]');
            if (!sel) return;
            const val = sel.value || '';
            sel.style.fontWeight = '700';
            sel.style.borderRadius = '6px';
            if (val.includes('red')) {
                sel.style.backgroundColor = '#fee2e2';
                sel.style.color = '#991b1b';
                sel.style.borderColor = '#ef4444';
            } else if (val.includes('yellow')) {
                sel.style.backgroundColor = '#fef3c7';
                sel.style.color = '#92400e';
                sel.style.borderColor = '#f59e0b';
            } else if (val.includes('green')) {
                sel.style.backgroundColor = '#dcfce7';
                sel.style.color = '#166534';
                sel.style.borderColor = '#22c55e';
            }
        };

        const updateLiveClock = () => {
            const clockEl = document.querySelector('.emg-live-clock');
            if (!clockEl) return;
            const now = new Date();
            const pad = (n) => String(n).padStart(2, '0');
            const dd = pad(now.getDate());
            const mm = pad(now.getMonth() + 1);
            const yyyy = now.getFullYear();
            let hours = now.getHours();
            const ampm = hours >= 12 ? 'PM' : 'AM';
            hours = hours % 12 || 12;
            const timeStr = `${dd}/${mm}/${yyyy} ${pad(hours)}:${pad(now.getMinutes())}:${pad(now.getSeconds())} ${ampm}`;
            clockEl.textContent = timeStr;
        };

        onMounted(() => {
            updateLiveClock();
            this._clockInterval = setInterval(updateLiveClock, 1000);
            setTimeout(() => {
                updateTriageColor();
                const sel = document.querySelector('.emg-triage-select select, select[id^="triage_level"]');
                if (sel) {
                    sel.addEventListener('change', updateTriageColor);
                }

                const closeBtn = document.querySelector('.btn-custom-close');
                if (closeBtn) {
                    closeBtn.addEventListener('click', async (ev) => {
                        ev.preventDefault();
                        ev.stopPropagation();
                        await this.model.root.discard();
                        this.actionService.doAction("hospital_management.action_hospital_emergency_treatment", { clearBreadcrumbs: true });
                    });
                }

                const clearBtn = document.querySelector('.btn-custom-clear');
                if (clearBtn) {
                    clearBtn.addEventListener('click', async (ev) => {
                        ev.preventDefault();
                        ev.stopPropagation();
                        await this.model.root.discard();
                        this.actionService.doAction({
                            type: 'ir.actions.act_window',
                            name: 'Emergency Treatment',
                            res_model: 'hospital.emergency.treatment',
                            view_mode: 'form',
                            views: [[false, 'form']],
                            target: 'current',
                        }, { clearBreadcrumbs: true });
                    });
                }
            }, 200);
        });

        onWillUnmount(() => {
            if (this._clockInterval) {
                clearInterval(this._clockInterval);
                this._clockInterval = null;
            }
        });
    }

    displayName() {
        return "PRE ADMISSION";
    }

    async beforeLeave(options = {}) {
        const root = this.model.root;
        if (root.dirty && !options.forceLeave) {
            const hasPatient = Boolean(
                root.data.patient_id || (root.data.patient_name && root.data.patient_name.trim())
            );
            if (!hasPatient) {
                await root.discard();
            }
        }
        return super.beforeLeave(options);
    }
}

export const emergencyTreatmentFormView = {
    ...formView,
    Controller: EmergencyTreatmentFormController,
};

registry.category("views").add("hospital_emergency_treatment_form_view", emergencyTreatmentFormView);
