_COMPATIBLE_MARK = "compatible;"
_CONTACT_ADDRESS_MARK = "+http"


# NOTE: a crawler that names itself writes one of these two marks in its user agent, and no current browser does, so a new crawler needs no entry here
def is_crawler_user_agent(user_agent: str) -> bool:
    lowered_user_agent = user_agent.lower()
    return (
        _COMPATIBLE_MARK in lowered_user_agent
        or _CONTACT_ADDRESS_MARK in lowered_user_agent
    )
