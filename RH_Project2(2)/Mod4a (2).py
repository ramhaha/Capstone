#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Sep 27 18:44:37 2024

@author: rameeshahaq_snhu
"""

from pymongo import MongoClient
from bson.objectid import ObjectId
class AnimalShelter(object):
    """ CRUD operations for Animal collection in MongoDB """

    def __init__(self, username, password, host, port):
        # Initializing the MongoClient. This helps to 
        # access the MongoDB databases and collections.
        # This is hard-wired to use the aac database, the 
        # animals collection, and the aac user.
        # Definitions of the connection string variables are
        # unique to the individual Apporto environment.
        #
        # You must edit the connection variables below to reflect
        # your own instance of MongoDB!
        #
        # Connection Variables
        #
        USER = username
        PASS = password
        HOST = host
        PORT = port
        #HOST = 'nv-desktop-services.apporto.com'
        #PORT = 31903
        DB = 'AAC'
        COL = 'animals'
        #
        # Initialize Connection
        #
        self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT))
        self.database = self.client['%s' % (DB)]
        self.collection = self.database['%s' % (COL)]
        
# Complete this create method to implement the C in CRUD.
    def create(self, data):
        if data is not None:  # Check if data is not None
            try:
                self.database.animals.insert_one(data)  # Attempt to insert the data
                return True  # Successful insert
            except Exception:
                return False  # Return False if  error occurs during insertion
        else:
            raise Exception("Nothing to save, because data parameter is empty")  # Raise an exception if data is None
            
# Create method to implement the R in CRUD.
    def read(self, query):
        if query is None:
           raise Exception("Query parameter cannot be None.")
       
        try:
           cursor = self.database.animals.find(query)  # Execute the query
           return list(cursor)  # Convert cursor to list and return
        except Exception:
            return []  # Return an empty list if error occurs
        
    # Update method to implement the U in CRUD.
    def update(self, lookup, updates):
        if lookup is None or updates is None:
            raise Exception("Both lookup and updates parameters cannot be None.")
        
        try:
            result = self.collection.update_many(lookup, {'$set': updates})  # Update documents
            return result.modified_count  # Return the number of modified documents
        except:
            print(f"An error occurred: {e}")
            return 0  # Return 0 if an error occurs
            
    # Delete method to implement the D in CRUD.
    def delete(self, query):
        if query is None:
            raise Exception("Query parameter cannot be None.")
        
        try:
            result = self.collection.delete_many(query)  # Delete documents
            return result.deleted_count  # Return the number of deleted documents
        except:
            print(f"An error occurred: {e}")
            return 0  # Return 0 if an error occurs
