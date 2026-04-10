from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from bson import ObjectId
from copy import deepcopy

class AsyncResult:
    def __init__(self, inserted_id=None, matched_count=0, modified_count=0):
        self.inserted_id = inserted_id
        self.matched_count = matched_count
        self.modified_count = modified_count


class FakeCursor:
    def __init__(self, docs):
        self.docs = docs

    def sort(self, sort_fields):
        if isinstance(sort_fields, list):
            for key, direction in reversed(sort_fields):
                self.docs.sort(key=lambda item: item.get(key), reverse=(direction == -1))
        else:
            self.docs.sort(key=lambda item: item.get(sort_fields[0]), reverse=(sort_fields[1] == -1))
        return self

    def limit(self, n):
        self.docs = self.docs[:n]
        return self

    async def to_list(self, length):
        return self.docs[:length]


def _matches_filter(doc, query):
    if not query:
        return True

    for key, value in query.items():
        if isinstance(value, dict):
            if '$gte' in value:
                if doc.get(key) == None:
                    return False
                if doc.get(key) < value['$gte']:
                    return False
            else:
                # Basic support for nested operators if needed
                for op, v in value.items():
                    if op == '$gte' and doc.get(key) < v:
                        return False
                    else:
                        return False
        else:
            if doc.get(key) != value:
                return False
    return True


def _apply_projection(doc, projection):
    if projection == None:
        return deepcopy(doc)

    if all(v in (0, False) for v in projection.values()):
        return {k: deepcopy(v) for k, v in doc.items() if projection.get(k, 1) != 0}

    result = {}
    for key, value in projection.items():
        if value and key in doc:
            result[key] = deepcopy(doc[key])
    return result


class InMemoryCollection:
    def __init__(self):
        self.documents = []
        self.indexes = []

    async def insert_one(self, doc):
        document = deepcopy(doc)
        if '_id' not in document:
            document['_id'] = ObjectId()
        self.documents.append(document)
        return AsyncResult(inserted_id=document['_id'])

    async def find_one(self, filter=None, projection=None):
        for doc in self.documents:
            if _matches_filter(doc, filter):
                return _apply_projection(doc, projection)
        return None

    def find(self, filter=None, projection=None):
        results = [_apply_projection(doc, projection) for doc in self.documents if _matches_filter(doc, filter)]
        return FakeCursor(results)

    async def update_one(self, filter, update, upsert=False):
        for i, doc in enumerate(self.documents):
            if _matches_filter(doc, filter):
                if '$set' in update:
                    self.documents[i].update(update['$set'])
                return AsyncResult(matched_count=1, modified_count=1)

        if upsert:
            new_doc = deepcopy(filter or {})
            if '$set' in update:
                new_doc.update(update['$set'])
            await self.insert_one(new_doc)
            return AsyncResult(matched_count=0, modified_count=0)

        return AsyncResult(matched_count=0, modified_count=0)

    async def delete_one(self, filter):
        for i, doc in enumerate(self.documents):
            if _matches_filter(doc, filter):
                self.documents.pop(i)
                return AsyncResult(matched_count=1, modified_count=1)
        return AsyncResult(matched_count=0, modified_count=0)

    async def create_index(self, key, unique=False):
        self.indexes.append((key, unique))
        return str(key)


class FakeDatabase:
    def __init__(self):
        self._collections = {}

    def __getattr__(self, name):
        if name not in self._collections:
            self._collections[name] = InMemoryCollection()
        return self._collections[name]


class FakeClient:
    def close(self):
        pass


mongo_url = os.environ.get('MONGO_URL')
db_name = os.environ.get('DB_NAME')

if mongo_url and db_name:
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    logging.info('Using MongoDB backend')
else:
    logging.warning('MONGO_URL or DB_NAME not set; using in-memory fallback database.')
    client = FakeClient()
    db = FakeDatabase()
