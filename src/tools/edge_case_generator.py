def has_step(workflow: dict, action: str, selector: str) -> bool:
    return any(
        step.get("action") == action and step.get("selector") == selector
        for step in workflow.get("steps", [])
    )


def get_site_url(workflow: dict) -> str:
    if workflow.get("site_url"):
        return workflow["site_url"]

    for step in workflow.get("steps", []):
        if step.get("action") == "navigate" and step.get("url"):
            return step["url"]

    return ""


def build_local_form_edge_cases(workflow: dict) -> list[dict]:
    site_url = get_site_url(workflow)

    required_steps_exist = all([
        has_step(workflow, "fill", "#name"),
        has_step(workflow, "select_option", "#country"),
        has_step(workflow, "check", "#terms"),
        has_step(workflow, "click", "#submit"),
    ])

    if not required_steps_exist:
        return []

    base_steps = [
        {
            "step_id": 1,
            "name": "open_local_homepage",
            "action": "navigate",
            "url": site_url
        },
        {
            "step_id": 2,
            "name": "verify_page_loaded",
            "action": "verify_text",
            "selector": "body",
            "expected_text": "Executor Test Site"
        }
    ]

    return [
        {
            "workflow_name": "edge_missing_name",
            "description": "Submit the form without entering a required name.",
            "site_url": site_url,
            "steps": base_steps + [
                {
                    "step_id": 3,
                    "name": "select_country",
                    "action": "select_option",
                    "selector": "#country",
                    "value_from": "credentials.country"
                },
                {
                    "step_id": 4,
                    "name": "accept_terms",
                    "action": "check",
                    "selector": "#terms"
                },
                {
                    "step_id": 5,
                    "name": "submit_form",
                    "action": "click",
                    "selector": "#submit"
                },
                {
                    "step_id": 6,
                    "name": "verify_name_validation",
                    "action": "verify_text",
                    "selector": "#result",
                    "expected_text": "Name is required"
                }
            ]
        },
        {
            "workflow_name": "edge_missing_country",
            "description": "Submit the form without selecting a required country.",
            "site_url": site_url,
            "steps": base_steps + [
                {
                    "step_id": 3,
                    "name": "fill_name",
                    "action": "fill",
                    "selector": "#name",
                    "value_from": "credentials.first_name"
                },
                {
                    "step_id": 4,
                    "name": "accept_terms",
                    "action": "check",
                    "selector": "#terms"
                },
                {
                    "step_id": 5,
                    "name": "submit_form",
                    "action": "click",
                    "selector": "#submit"
                },
                {
                    "step_id": 6,
                    "name": "verify_country_validation",
                    "action": "verify_text",
                    "selector": "#result",
                    "expected_text": "Country is required"
                }
            ]
        },
        {
            "workflow_name": "edge_terms_not_accepted",
            "description": "Submit the form without accepting required terms.",
            "site_url": site_url,
            "steps": base_steps + [
                {
                    "step_id": 3,
                    "name": "fill_name",
                    "action": "fill",
                    "selector": "#name",
                    "value_from": "credentials.first_name"
                },
                {
                    "step_id": 4,
                    "name": "select_country",
                    "action": "select_option",
                    "selector": "#country",
                    "value_from": "credentials.country"
                },
                {
                    "step_id": 5,
                    "name": "submit_form",
                    "action": "click",
                    "selector": "#submit"
                },
                {
                    "step_id": 6,
                    "name": "verify_terms_validation",
                    "action": "verify_text",
                    "selector": "#result",
                    "expected_text": "Please accept terms"
                }
            ]
        }
    ]


def has_saucedemo_login(workflow: dict) -> bool:
    return all([
        has_step(workflow, "fill", "#user-name"),
        has_step(workflow, "fill", "#password"),
        has_step(workflow, "click", "#login-button"),
    ])


def has_saucedemo_checkout(workflow: dict) -> bool:
    return all([
        has_step(workflow, "fill", "[data-test='firstName']"),
        has_step(workflow, "fill", "[data-test='lastName']"),
        has_step(workflow, "fill", "[data-test='postalCode']"),
        has_step(workflow, "click", "[data-test='continue']"),
    ])


def saucedemo_login_steps(site_url: str, username_from: str, password_from: str) -> list[dict]:
    return [
        {
            "step_id": 1,
            "name": "open_login_page",
            "action": "navigate",
            "url": site_url
        },
        {
            "step_id": 2,
            "name": "fill_username",
            "action": "fill",
            "selector": "#user-name",
            "value_from": username_from
        },
        {
            "step_id": 3,
            "name": "fill_password",
            "action": "fill",
            "selector": "#password",
            "value_from": password_from
        },
        {
            "step_id": 4,
            "name": "submit_login",
            "action": "click",
            "selector": "#login-button"
        }
    ]


def saucedemo_reach_checkout_steps(site_url: str) -> list[dict]:
    return saucedemo_login_steps(
        site_url,
        "credentials.saucedemo_username",
        "credentials.saucedemo_password"
    ) + [
        {
            "step_id": 5,
            "name": "verify_products_page",
            "action": "verify_text",
            "selector": ".title",
            "expected_text": "Products"
        },
        {
            "step_id": 6,
            "name": "add_backpack_to_cart",
            "action": "click",
            "selector": "[data-test='add-to-cart-sauce-labs-backpack']"
        },
        {
            "step_id": 7,
            "name": "open_cart",
            "action": "click",
            "selector": ".shopping_cart_link"
        },
        {
            "step_id": 8,
            "name": "start_checkout",
            "action": "click",
            "selector": "[data-test='checkout']"
        }
    ]


def build_saucedemo_edge_cases(workflow: dict) -> list[dict]:
    site_url = get_site_url(workflow)
    edge_cases = []

    if has_saucedemo_login(workflow):
        edge_cases.extend([
            {
                "workflow_name": "edge_login_missing_username",
                "description": "Try to log in without a username.",
                "site_url": site_url,
                "steps": [
                    {
                        "step_id": 1,
                        "name": "open_login_page",
                        "action": "navigate",
                        "url": site_url
                    },
                    {
                        "step_id": 2,
                        "name": "fill_password",
                        "action": "fill",
                        "selector": "#password",
                        "value_from": "credentials.saucedemo_password"
                    },
                    {
                        "step_id": 3,
                        "name": "submit_login",
                        "action": "click",
                        "selector": "#login-button"
                    },
                    {
                        "step_id": 4,
                        "name": "verify_username_required",
                        "action": "verify_text",
                        "selector": "[data-test='error']",
                        "expected_text": "Username is required"
                    }
                ]
            },
            {
                "workflow_name": "edge_login_wrong_password",
                "description": "Try to log in with an invalid password.",
                "site_url": site_url,
                "steps": saucedemo_login_steps(
                    site_url,
                    "credentials.saucedemo_username",
                    "credentials.saucedemo_wrong_password"
                ) + [
                    {
                        "step_id": 5,
                        "name": "verify_login_rejected",
                        "action": "verify_text",
                        "selector": "[data-test='error']",
                        "expected_text": "Username and password do not match"
                    }
                ]
            }
        ])

    if has_saucedemo_checkout(workflow):
        edge_cases.extend([
            {
                "workflow_name": "edge_checkout_missing_first_name",
                "description": "Try to continue checkout without a first name.",
                "site_url": site_url,
                "steps": saucedemo_reach_checkout_steps(site_url) + [
                    {
                        "step_id": 9,
                        "name": "fill_last_name",
                        "action": "fill",
                        "selector": "[data-test='lastName']",
                        "value_from": "credentials.last_name"
                    },
                    {
                        "step_id": 10,
                        "name": "fill_postal_code",
                        "action": "fill",
                        "selector": "[data-test='postalCode']",
                        "value_from": "credentials.postal_code"
                    },
                    {
                        "step_id": 11,
                        "name": "continue_checkout",
                        "action": "click",
                        "selector": "[data-test='continue']"
                    },
                    {
                        "step_id": 12,
                        "name": "verify_first_name_required",
                        "action": "verify_text",
                        "selector": "[data-test='error']",
                        "expected_text": "First Name is required"
                    }
                ]
            },
            {
                "workflow_name": "edge_checkout_missing_postal_code",
                "description": "Try to continue checkout without a postal code.",
                "site_url": site_url,
                "steps": saucedemo_reach_checkout_steps(site_url) + [
                    {
                        "step_id": 9,
                        "name": "fill_first_name",
                        "action": "fill",
                        "selector": "[data-test='firstName']",
                        "value_from": "credentials.first_name"
                    },
                    {
                        "step_id": 10,
                        "name": "fill_last_name",
                        "action": "fill",
                        "selector": "[data-test='lastName']",
                        "value_from": "credentials.last_name"
                    },
                    {
                        "step_id": 11,
                        "name": "continue_checkout",
                        "action": "click",
                        "selector": "[data-test='continue']"
                    },
                    {
                        "step_id": 12,
                        "name": "verify_postal_code_required",
                        "action": "verify_text",
                        "selector": "[data-test='error']",
                        "expected_text": "Postal Code is required"
                    }
                ]
            }
        ])

    return edge_cases


def build_edge_case_workflows(workflow: dict) -> list[dict]:
    return (
        build_local_form_edge_cases(workflow)
        + build_saucedemo_edge_cases(workflow)
    )
