import os
from clients.supabase_client import supabase
from clients.groq_client import groq_client
from service.embeddings import embedding_model
from agents.base_agent import BaseAgent


class KnowledgeAgent(BaseAgent):

    def get_embedding(self, text: str):
        return embedding_model.encode(text).tolist()

    def search_chunks(self, query_embedding, top_k=5):

        response = supabase.rpc(
            "match_document_chunks",
            {
                "query_embedding": query_embedding,
                "match_count": top_k
            }
        ).execute()

        return response.data

    def generate_answer(self, query, context_chunks):

        context_text = "\n\n".join(
            [chunk["chunk_text"][:500] for chunk in context_chunks[:3]]
        )

        prompt = f"""You are SaathiOS HR Copilot, helping employees with HR policies and procedures.

Answer using only the provided context. If information isn't available, clearly say so. Keep responses professional and concise.

CONTEXT:
{context_text}

QUESTION: {query}

Answer:"""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    def handle(self, query: str):

        if not query.strip():
            return {
                "agent": "knowledge",
                "answer": "I'm here to help! Could you please share your HR question?"
            }

        query_embedding = self.get_embedding(query)

        chunks = self.search_chunks(query_embedding)

        if not chunks:
            return {
                "agent": "knowledge",
                "answer": "I don't have information on that topic in our HR documentation. Please try rephrasing your question or contact HR directly.",
                "sources": []
            }

        answer = self.generate_answer(query, chunks)

        return {
            "agent": "knowledge",
            "answer": answer,
            "sources": [
                {
                    "text": chunk["chunk_text"][:200],
                    "document_id": chunk["document_id"]
                }
                for chunk in chunks
            ]
        }