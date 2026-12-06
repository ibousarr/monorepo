from typing import Annotated
from pydantic import AfterValidator
from telephone_senegal import valider_et_formater_senegal

SenegalPhoneNumber = Annotated[
    str,
    AfterValidator(lambda v: valider_et_formater_senegal(v, compact=False)["numero"]),
]

SenegalPhoneE164 = Annotated[
    str,
    AfterValidator(lambda v: valider_et_formater_senegal(v, compact=True)["numero"]),
]

SenegalMobileE164 = Annotated[
    str,
    AfterValidator(
        lambda v: valider_et_formater_senegal(v, compact=True, mobile_uniquement=True)["numero"]
    ),
]
