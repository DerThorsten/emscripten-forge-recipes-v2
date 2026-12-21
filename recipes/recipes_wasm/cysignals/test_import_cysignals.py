import pytest


def test_sig_on_off():
    # sig_on() / sig_off() without a signal
    from cysignals.tests import test_sig_off

    test_sig_off()


def test_sig_retry():
    # longjmp back to sig_on(), ten times
    from cysignals.tests import test_sig_retry

    assert test_sig_retry() == 10


def test_sig_check():
    from cysignals.signals import sig_print_exception  # noqa: F401
    from cysignals.tests import sig_check_bench

    sig_check_bench()


def test_sig_error():
    # a signal (SIGABRT) raised inside sig_on(): the handler jumps back to
    # sig_on() and the Python exception set before is raised
    from cysignals.tests import test_sig_error

    with pytest.raises(ValueError, match="some error"):
        test_sig_error()
    # and the interpreter still works, again
    with pytest.raises(ValueError, match="some error"):
        test_sig_error()
