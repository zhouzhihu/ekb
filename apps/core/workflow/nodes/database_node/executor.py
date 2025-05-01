# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： executor.py
    @date：2025/4/30 星期三 15:27 
    @desc:
"""
import json
import re
import records
from sqlalchemy import text, create_engine, inspect


class SQLExecute:
    def __init__(self, db_uri: str, query: str, format: str = "json", config_options: dict = None):
        self.db_uri = db_uri
        self.query = query
        self.format = format
        self.config_options = config_options

    def execute(self):
        if not self.db_uri:
            raise ValueError("Database URI is not provided.")
        if not self.query:
            raise ValueError("Query is not provided.")
        if not self.config_options:
            self.config_options = {}
        db = records.Database(self.db_uri, **self.config_options)
        try:
            if re.match(r'^\s*(SELECT|WITH)\s+', self.query, re.IGNORECASE):
                rows = db.query(self.query)
                if self.format == "json":
                    result = rows.as_dict()
                    yield result
                elif self.format == "md":
                    result = str(rows.dataset)
                    yield result
                # elif self.format == "csv":
                #     result = rows.export("csv").encode()
                #     yield self.create_blob_message(
                #         result, meta={"mime_type": "text/csv", "filename": "result.csv"}
                #     )
                # elif self.format == "yaml":
                #     result = rows.export("yaml").encode()
                #     yield self.create_blob_message(
                #         result,
                #         meta={"mime_type": "text/yaml", "filename": "result.yaml"},
                #     )
                # elif self.format == "xlsx":
                #     result = rows.export("xlsx")
                #     yield self.create_blob_message(
                #         result,
                #         meta={
                #             "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                #             "filename": "result.xlsx",
                #         },
                #     )
                # elif self.format == "html":
                #     result = rows.export("html").encode()
                #     yield self.create_blob_message(
                #         result,
                #         meta={"mime_type": "text/html", "filename": "result.html"},
                #     )
                else:
                    raise ValueError(f"Unsupported format: {format}")
            else:
                with db.get_connection() as conn:
                    trans = conn.transaction()
                    try:
                        result = conn.bulk_query(text(self.query))
                        affected_rows = result.rowcount
                        trans.commit()
                        yield f"Query executed successfully. Affected rows: {affected_rows}"
                    except Exception as e:
                        trans.rollback()
                        raise ValueError(f"Error: {str(e)}")
        finally:
            db.close()

class TableSchema:
    def __init__(self, db_uri: str, db_schema: str = None, tables: list[str]=None, config_options: dict = None):
        self.db_uri = db_uri
        self.db_schema = db_schema
        self.tables = tables
        self.config_options = config_options

    def execute(self):
        if not self.db_uri:
            raise ValueError("Database URI is not provided.")
        if not self.config_options:
            self.config_options = {}
        engine = create_engine(self.db_uri, **self.config_options)
        inspector = inspect(engine)
        if not self.tables:
            self.tables = inspector.get_table_names(schema=self.db_schema)
        schema_info = {}
        with engine.connect() as _:
            for table_name in self.tables:
                # Basic table info
                table_info = {
                    "table_name": table_name,
                    "columns": [],
                    "primary_keys": inspector.get_pk_constraint(table_name, schema=self.db_schema).get('constrained_columns',
                                                                                               []),
                    "foreign_keys": [],
                    "indexes": []
                }

                # Get table comment
                try:
                    table_info["comment"] = inspector.get_table_comment(table_name, schema=self.db_schema).get('text', '')
                except NotImplementedError:
                    table_info["comment"] = ""

                # Get foreign keys
                try:
                    for fk in inspector.get_foreign_keys(table_name, schema=self.db_schema):
                        table_info["foreign_keys"].append({
                            "referred_table": fk['referred_table'],
                            "referred_columns": fk['referred_columns'],
                            "constrained_columns": fk['constrained_columns']
                        })
                except NotImplementedError:
                    pass

                # Get indexes
                try:
                    for idx in inspector.get_indexes(table_name, schema=self.db_schema):
                        table_info["indexes"].append({
                            "name": idx['name'],
                            "columns": idx['column_names'],
                            "unique": idx['unique']
                        })
                except NotImplementedError:
                    pass

                # Get columns
                try:
                    columns = inspector.get_columns(table_name, schema=self.db_schema)
                    table_info["columns"] = [
                        {
                            "name": col["name"],
                            "type": str(col["type"]),
                            "nullable": col.get("nullable", True),
                            "default": col.get("default"),
                            "comment": col.get("comment", ""),
                        }
                        for col in columns
                    ]

                    schema_info[table_name] = table_info
                except Exception as e:
                    schema_info[table_name] = f"Error getting schema: {str(e)}"
        yield json.dumps(schema_info, ensure_ascii=False)