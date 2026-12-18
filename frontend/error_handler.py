
import logging
from functools import wraps

import streamlit as st


# ============================================================
# APPLICATION LOGGER
# ============================================================

logger = logging.getLogger("anantageovision")


# ============================================================
# FRIENDLY ERROR MESSAGES
# ============================================================

def get_error_message(error):

    if isinstance(error, FileNotFoundError):

        return (
            "A required analytical file is missing. "
            "Please verify the demonstration dataset."
        )

    if isinstance(error, PermissionError):

        return (
            "The application could not access "
            "a required file."
        )

    if isinstance(error, MemoryError):

        return (
            "The application has insufficient memory "
            "to complete this operation."
        )

    if isinstance(error, ConnectionError):

        return (
            "A network connection could not be established. "
            "Please check your internet connection."
        )

    return (
        "An unexpected error occurred while loading "
        "this module. Please try again."
    )


# ============================================================
# SAFE PAGE EXECUTION
# ============================================================

def safe_page(page_name):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            try:

                return function(*args, **kwargs)

            except Exception as error:

                logger.error(
                    "Module failure | Page: %s | Type: %s",
                    page_name,
                    type(error).__name__
                )

                st.error(
                    f"{page_name} could not be loaded."
                )

                st.warning(
                    get_error_message(error)
                )

                left, right = st.columns(2)

                with left:

                    if st.button(
                        "RETRY MODULE",
                        key=f"retry_{page_name}"
                    ):

                        st.rerun()

                with right:

                    if st.button(
                        "RETURN TO HOME",
                        key=f"home_{page_name}"
                    ):

                        st.session_state.current_page = (
                            "landing"
                        )

                        st.rerun()

                return None

        return wrapper

    return decorator
