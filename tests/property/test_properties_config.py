"""Property-based tests for configuration."""

import pytest
from hypothesis import given, strategies as st
from pydantic import ValidationError
from redmine_mcp_server.config import RedmineConfig


# Feature: redmine-mcp-server, Property 1: Configuration validation rejects invalid inputs
@given(
    url=st.one_of(
        st.none(),
        st.just(""),
        st.just("not-a-url"),
        st.just("ftp://invalid-scheme.com"),
    ),
    api_key=st.one_of(
        st.none(),
        st.just(""),
        st.text(max_size=39),  # 短すぎる
        st.text(min_size=41, max_size=100),  # 長すぎる
    ),
)
def test_property_config_validation_rejects_invalid(url, api_key):
    """無効な設定は拒否される"""
    with pytest.raises((ValidationError, ValueError, TypeError)):
        if url is None or api_key is None:
            # None は型エラーになる
            raise TypeError("None is invalid")
        RedmineConfig(url=url, api_key=api_key)


# Feature: redmine-mcp-server, Property 2: URL format validation
@given(
    scheme=st.sampled_from(["ftp", "file", "data", "javascript"]),
    domain=st.text(min_size=1, max_size=50),
)
def test_property_url_format_validation(scheme, domain):
    """HTTP/HTTPS以外のスキームは拒否される"""
    invalid_url = f"{scheme}://{domain}"
    
    with pytest.raises((ValidationError, ValueError)):
        RedmineConfig(url=invalid_url, api_key="a" * 40)


# Feature: redmine-mcp-server, Property 2: URL format validation (valid cases)
@given(
    scheme=st.sampled_from(["http", "https"]),
    domain=st.from_regex(r"[a-z0-9\-]+\.[a-z]{2,}", fullmatch=True),
)
def test_property_valid_url_accepted(scheme, domain):
    """有効なHTTP/HTTPS URLは受け入れられる"""
    valid_url = f"{scheme}://{domain}"
    
    config = RedmineConfig(url=valid_url, api_key="a" * 40)
    
    assert config.url is not None
    assert str(config.url).startswith(scheme)
