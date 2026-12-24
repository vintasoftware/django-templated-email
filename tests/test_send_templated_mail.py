from django.core.mail.backends.locmem import EmailBackend
from django.test import TestCase

from unittest.mock import patch, Mock

from templated_email import send_templated_mail


class SendTemplatedMailTestCase(TestCase):
    TEST_ARGS = ['a_template_name', 'from@example.com', ['to@example.com'],
                 {'context': 'content'}]
    TEST_KWARGS = {
        'cc': ['cc@example.com'],
        'bcc': ['bcc@example.com'],
        'fail_silently': True,
        'headers': {'A_HEADER': 'foo'},
        'template_prefix': 'prefix',
        'template_suffix': 'suffix',
        'something': 'else',
        'create_link': False,
    }

    def test_send_templated_mail_returns_send_response(self):
        mocked_connection = Mock()
        ret = send_templated_mail(*self.TEST_ARGS, connection=mocked_connection,
                                  **self.TEST_KWARGS)
        self.assertTrue(ret is mocked_connection.send.return_value)

    def test_with_connection_in_args(self):
        mocked_connection = Mock()
        send_templated_mail(*self.TEST_ARGS, connection=mocked_connection,
                            **self.TEST_KWARGS)

        kwargs = dict(self.TEST_KWARGS)
        del kwargs['template_prefix']
        del kwargs['template_suffix']
        mocked_connection.send.assert_called_with(*self.TEST_ARGS, **kwargs)

    @patch('templated_email.get_connection')
    def test_with_email_backend_connection(self, mocked_get_connection):
        email_conn = EmailBackend()
        ret = send_templated_mail(*self.TEST_ARGS, connection=email_conn,
                                  **self.TEST_KWARGS)

        mocked_get_connection.assert_called_with(template_prefix='prefix',
                                                 template_suffix='suffix')
        mocked_tb = mocked_get_connection.return_value
        kwargs = dict(self.TEST_KWARGS)
        del kwargs['template_prefix']
        del kwargs['template_suffix']
        kwargs['connection'] = email_conn
        mocked_tb.send.assert_called_with(*self.TEST_ARGS, **kwargs)
        self.assertIs(ret, mocked_tb.send.return_value)

    def test_with_template_backend_and_email_connection(self):
        mocked_tb = Mock()
        email_conn = EmailBackend()
        ret = send_templated_mail(
            *self.TEST_ARGS,
            template_backend=mocked_tb,
            connection=email_conn,
            **self.TEST_KWARGS,
        )

        kwargs = dict(self.TEST_KWARGS)
        del kwargs['template_prefix']
        del kwargs['template_suffix']
        kwargs['connection'] = email_conn
        mocked_tb.send.assert_called_with(*self.TEST_ARGS, **kwargs)
        self.assertIs(ret, mocked_tb.send.return_value)

    @patch('templated_email.get_connection')
    def test_without_connection_in_args(self, mocked_get_connection):
        send_templated_mail(*self.TEST_ARGS, **self.TEST_KWARGS)

        mocked_get_connection.assert_called_with(template_prefix='prefix',
                                                 template_suffix='suffix')

        mocked_connection = mocked_get_connection.return_value
        kwargs = dict(self.TEST_KWARGS)
        del kwargs['template_prefix']
        del kwargs['template_suffix']
        mocked_connection.send.assert_called_with(*self.TEST_ARGS, **kwargs)
