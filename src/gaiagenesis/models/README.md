# Models

This package currently contains stoichiometric reaction-extent accounting only. It enforces species inventories and mass-closure diagnostics but does not represent reaction kinetics, equilibrium, transport, algal physiology or crop growth.


The evidence-aware capability registry in `registry.py` describes the selected executable models, scenario domains, native time bases, upstream pins, maturity labels, canonical-mapping status and explicit limitations. It is descriptive metadata, not a validation claim. The maturity field is restricted to IMPLEMENTED / TESTED / CALIBRATED / VALIDATED, while execution_profile separately marks ARCH_EXPLORE or ACCOUNTING_ONLY. A runnable adapter can therefore be IMPLEMENTED while its scientific use remains exploratory and unvalidated. Access it through `gaiagenesis models` or the local application's Model Registry tab.
