"""Eight disputes from the sources, in a register: what it shows as written, and with each side's reading spelt out.
The disputes are real and the paper gives their sources. The entries are made up from them: no party wrote in a register."""
from common import *

# (who, object, content). |a marks a reading, and is left out as written. A name after = is what the object also is called.
CASES = {
    "the squirrel": [("Camper_1", "man", "goes_round|directions"), ("Camper_2", "man", "~goes_round|sides")],
    "Nix v. Hedden": [("Nix", "tomato", "fruit|botany"), ("Hedden", "tomato", "~fruit|table"),
                      ("Nix", "the_Act", "means_botany"), ("Hedden", "the_Act", "~means_botany")],
    "Frigaliment": [("Seller", "shipment", "chicken|any_age"), ("Buyer", "shipment", "~chicken|young"),
                    ("Buyer", "contract", "means_young"), ("Seller", "contract", "~means_young")],
    "Pluto": [("Textbook", "pluto", "planet|as_in_2004"), ("IAU", "pluto", "~planet|as_in_B5")],
    "N-rays": [("Blondlot", "n_rays", "seen|as_brightening"), ("Wood", "n_rays", "~seen|as_brightening")],
    "Raffles v. Wichelhaus": [("Seller", "cotton", "ex_peerless|december"), ("Buyer", "cotton", "ex_peerless|october")],
    "Mars Climate Orbiter": [("Ground", "firing", "impulse_n|pound_seconds"), ("Navigation", "firing", "impulse_n|newton_seconds")],
    "element 43": [("Noddack", "masurium=element_43", "seen_in_1925"), ("Critics", "element_43", "~seen_in_1925")]}


def shows(case, readings):
    acts = [dict(kind="register", author=who, object=x.split("=")[-1 if readings else 0],
                 content=c.replace("|", "_") if readings else c.split("|")[0]) for who, x, c in case]
    rec, number, _ = replay(acts)
    out = [f"clash on {x}⟨{min(cs, key=len)}⟩" for x, cs in sorted(standing(rec, number, licences=False)[2])]
    held = {}
    for a in acts:
        held.setdefault(f"{a['object']}⟨{a['content']}⟩", set()).add(a["author"])
    return "; ".join(out + [f"agreement on {p}" for p, who in held.items() if len(who) > 1]) or "nothing"


if __name__ == "__main__":
    for name, case in CASES.items():
        print(f"{name}\n  as written:    {shows(case, False)}\n  with readings: {shows(case, True)}")
