import uuid
import pytest
from framework.client import Client
@pytest.fixture
def clients():
    a,c=Client("admin"),Client("customer")
    yield a,c
    a.session.close()
    c.session.close()
@pytest.fixture
def account(clients):
    a,c=clients
    key="customer-"+uuid.uuid4().hex
    assert a.call("POST","/accounts",json={"id":key,"balance":5000}).status_code==201
    return key
