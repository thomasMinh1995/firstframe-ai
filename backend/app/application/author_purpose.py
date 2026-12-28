"""Compare the planner's trip and decision with actions attested in the brief."""
import re

from app.application.review_opposition import normalized


def matches_decision(base, choice, step, actor, old):
    # A decision can paraphrase a performed choice, never prove it. Keep
    # the complete action list and allow only a restatement of the old action.
    intro, _, _ = choice.key.partition(", ")
    leads = [""]
    if intro.startswith("thay vì "):
        leads.append(intro + ", ")
        if intro == f"thay vì {old.split()[0]} tiếp":
            leads.extend([f"thay vì tiếp tục {old}, ", f"thay vì tiếp tục {old} trong bất tiện, "])
    actions = step.removeprefix(actor + " ").removesuffix(".")
    text = normalized(base).removesuffix(".")
    return any(text == f"{lead}{actor} {decision}{action}"
               for lead in leads for decision in ("", "quyết định ")
               for action in (actions, actions.replace(", ", " và ")))


def _matches_trip(first, wish, trip, place, action, location):
    # Match the actual trip BEFORE the purpose clause. The wish supplies
    # the recipient and contents of the delivery, not evidence of travel.
    event, reason, purpose = first.partition(" để ")
    origin = f"{location}, {action}, "
    if not location or not trip.key.startswith(origin):
        return False
    cargo = trip.key.removeprefix(origin).removesuffix(".")
    destinations = [location]
    if location.endswith(" về"):
        destinations.append(location + " nhà")
    if event != trip.key.removesuffix(".") and not any(
        event in (f"{action} {where} với {cargo}", f"{action} {where}, {cargo}") for where in destinations
    ):
        return False
    if not reason:
        return True
    request = re.fullmatch(r"(\w+) muốn (?:ăn|nhận|dùng) ([\w ]+)", wish.key.removesuffix("."))
    if not request:
        return False
    container, contents = place.items
    purposes = [f"mang {request[2]} cho {request[1]}"]
    if request[2] == contents + " đầu mùa":
        purposes.append(f"mang quà đầu mùa cho {request[1]}")
    return (purpose in purposes and (request[2] + " ").startswith(contents + " ")
            and (cargo + " ").startswith(f"{container} {contents} "))


def _matches_consequence(rest, cause, stop, actor, place):
    if rest == cause.key + " " + stop.key:
        return True
    # A joined cause and stop may name the contents of the slipping item
    # and omit the intensifier. Compare direction, actor and both actions.
    if not stop.key.startswith(actor + " "):
        return False
    container, contents = place.items
    _, _, item = container.partition(" ")
    problem = cause.key.removesuffix(".")
    if not item or not problem.startswith(f"một {item} "):
        return False
    expanded = problem.replace(f"một {item} ", f"một {item} {contents} ", 1)
    caused = expanded.replace(", ", " khiến ", 1)
    expanded = expanded.replace(", ", " làm ", 1).replace(" lệch hẳn ", " lệch ")
    brake = stop.key.removeprefix(actor + " ").replace(", ", " và ")
    return any(rest == f"{event}, buộc {actor} phải {action}"
               for event in (problem, expanded, caused)
               for action in (brake, brake.replace("chống chân xuống đất.", "chống chân dừng lại.")))


def matches_preparation(beginning, setup, actor, old, location, place):
    text = normalized(beginning)
    if text == " ".join(p.key for p in setup):
        return True
    if len(setup) != 4:
        return False
    wish, trip, cause, stop = setup
    first, _, rest = text.partition(". ")
    return (_matches_trip(first, wish, trip, place, f"{actor} {old}", location)
            and _matches_consequence(rest, cause, stop, actor, place))
