import asyncio
import io
import httpx
from pypdf import PdfWriter

from app.database import Base, SessionLocal, engine
from app.intelligence.rag import ingest_curated_legal_knowledge
from app.main import app
from app.seed_demo import seed_demonstration_data


def _setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ingest_curated_legal_knowledge(db)
        seed_demonstration_data(db)
    finally:
        db.close()


def _make_sample_pdf_bytes() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=400, height=400)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def test_public_health_knowledge_intake_and_legal_aid():
    _setup_db()

    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            # 1. Health & explicit AI demo mode banner
            health = await client.get("/api/v1/health")
            assert health.status_code == 200
            assert health.json()["status"] == "ok"
            assert health.json()["ai_is_demo_mode"] is True

            # 2. All 10 domains present
            domains = await client.get("/api/v1/knowledge/domains")
            assert domains.status_code == 200
            assert len(domains.json()["domains"]) == 10

            # 3. Search provisions (Understand My Rights) without login
            provs = await client.get("/api/v1/knowledge/provisions", params={"q": "married daughter father property"})
            assert provs.status_code == 200
            items = provs.json()["items"]
            assert len(items) >= 1
            assert "Hindu Succession Act" in items[0]["section_or_citation"]

            # 4. Legal Aid directory & Section 12(c) clarification
            aid = await client.get("/api/v1/knowledge/legal-aid")
            assert aid.status_code == 200
            assert "Section 12(c)" in aid.json()["statutory_entitlement"]["citation"]
            assert any("Karnataka" in inst["name"] for inst in aid.json()["institutions"])

            # 5. Progressive Conversational Intake (asks ONE question at a time, separates epistemic buckets)
            intake1 = await client.post(
                "/api/v1/knowledge/intake/evaluate",
                json={
                    "initial_narrative": "My father passed away. My brothers are saying that I have no right to his property because I am married.",
                    "answers": {},
                },
            )
            assert intake1.status_code == 200
            body1 = intake1.json()
            assert body1["detected_domain"] == "inheritance_succession"
            assert body1["intake_complete"] is False
            assert body1["next_question"]["key"] == "location"
            assert len(body1["epistemic_summary"]["user_stated_facts"]) == 1
            assert len(body1["epistemic_summary"]["preliminary_ai_interpretations"]) >= 1

    _run_async(_scenario())


def test_granular_consent_document_isolation_and_demo_workflows():
    _setup_db()

    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            c_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            assert c_login.status_code == 200
            c_headers = {"Authorization": f"Bearer {c_login.json()['access_token']}"}

            l1_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "meera.kulkarni.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            assert l1_login.status_code == 200
            l1_headers = {"Authorization": f"Bearer {l1_login.json()['access_token']}"}

            l2_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "suresh.gowda.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            assert l2_login.status_code == 200
            l2_headers = {"Authorization": f"Bearer {l2_login.json()['access_token']}"}

            # Client sees BOTH documents (shared RTC + unshared private FD note)
            c_docs = (await client.get("/api/v1/documents", headers=c_headers)).json()["documents"]
            assert len(c_docs) >= 2
            unshared_doc = next(d for d in c_docs if "unshared" in d["original_filename"])
            shared_doc = next(d for d in c_docs if "rtc" in d["original_filename"])

            # Consented Lawyer 1 ONLY sees the 1 shared document — NEVER the unshared document!
            l1_docs = (await client.get("/api/v1/documents", headers=l1_headers)).json()["documents"]
            l1_doc_ids = [d["id"] for d in l1_docs]
            assert shared_doc["id"] in l1_doc_ids
            assert unshared_doc["id"] not in l1_doc_ids

            # Direct download attempt by Lawyer 1 on unshared document MUST return 403 FORBIDDEN!
            forbidden_dl = await client.get(f"/api/v1/documents/{unshared_doc['id']}/download", headers=l1_headers)
            assert forbidden_dl.status_code == 403

            # Unconsented Lawyer 2 attempting to view Client's case MUST return 403 FORBIDDEN!
            demo_case_id = shared_doc["case_id"]
            forbidden_case = await client.get(f"/api/v1/cases/{demo_case_id}", headers=l2_headers)
            assert forbidden_case.status_code == 403

            # Consented Lawyer 1 accesses Dual Explanation & AI-Assisted Drafting Studio
            l1_ws = await client.get(f"/api/v1/cases/{demo_case_id}", headers=l1_headers)
            assert l1_ws.status_code == 200
            ws_json = l1_ws.json()
            assert "client_explanation" in ws_json["dual_explanation"]
            assert "lawyer_explanation" in ws_json["dual_explanation"]

            draft = await client.post(
                "/api/v1/cases/workspace/drafting",
                headers=l1_headers,
                json={"draft_type": "PARTITION_LEGAL_NOTICE", "case_id": demo_case_id},
            )
            assert draft.status_code == 200
            assert draft.json()["is_ai_assisted_draft"] is True

    _run_async(_scenario())


def test_end_to_end_registration_upload_consultation_and_revocation():
    _setup_db()

    async def _scenario():
        import uuid

        suffix = uuid.uuid4().hex[:8]
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            # 1. Register new Client
            reg_c = await client.post(
                "/api/v1/auth/register/client",
                json={
                    "full_name": "Kavitha Gowda",
                    "email": f"kavitha.{suffix}@example.com",
                    "password": "SecurePassword123",
                    "district": "Bengaluru Urban",
                },
            )
            assert reg_c.status_code == 201
            c_headers = {"Authorization": f"Bearer {reg_c.json()['access_token']}"}

            # 2. Register new Lawyer -> MUST start as PENDING_VERIFICATION
            reg_l = await client.post(
                "/api/v1/auth/register/lawyer",
                json={
                    "full_name": "Adv. Nandini Hegde",
                    "email": f"nandini.{suffix}@example.com",
                    "password": "SecurePassword123",
                    "bar_council_number": f"KAR/{suffix}/2019",
                    "office_city": "Bengaluru",
                },
            )
            assert reg_l.status_code == 201
            lawyer_user = reg_l.json()["user"]
            assert lawyer_user["lawyer_profile"]["verification_status"] == "PENDING_VERIFICATION"
            l_headers = {"Authorization": f"Bearer {reg_l.json()['access_token']}"}

            # 3. Create Case from Guided Intake
            created_case = await client.post(
                "/api/v1/cases",
                headers=c_headers,
                json={
                    "title": "Shared Household & Stridhan Protection",
                    "domain_category": "matrimonial_residence",
                    "summary": "Facing pressure to vacate matrimonial flat in Bengaluru and seeking return of wedding gold.",
                    "district": "Bengaluru Urban",
                    "answers": {"house_ownership": "Husband's name"},
                },
            )
            assert created_case.status_code == 201
            case_id = created_case.json()["id"]

            # 4. Upload 1 PDF and 1 TXT document
            up_pdf = await client.post(
                "/api/v1/documents/upload",
                headers=c_headers,
                files={"file": ("residence_scan.pdf", _make_sample_pdf_bytes(), "application/pdf")},
                data={"category": "IDENTITY_FAMILY", "case_id": case_id},
            )
            assert up_pdf.status_code == 201
            pdf_id = up_pdf.json()["id"]

            txt_bytes = b"Jewellery Invoice dated 14/05/2021 in Bengaluru for Rs. 4,20,000 in favour of Smt. Kavitha Gowda."
            up_txt = await client.post(
                "/api/v1/documents/upload",
                headers=c_headers,
                files={"file": ("gold_invoice.txt", txt_bytes, "text/plain")},
                data={"category": "FINANCIAL_RECORD", "case_id": case_id},
            )
            assert up_txt.status_code == 201
            txt_id = up_txt.json()["id"]
            assert up_txt.json()["metadata"]["is_legally_verified"] is False
            assert len(up_txt.json()["extracted_entities"]) >= 2

            # 5. Request Consultation sharing ONLY txt_id (NOT pdf_id!)
            consult = await client.post(
                "/api/v1/lawyers/consultations",
                headers=c_headers,
                json={
                    "case_id": case_id,
                    "lawyer_user_id": lawyer_user["id"],
                    "client_message": "Please advise on Section 17 residence protection.",
                    "shared_document_ids": [txt_id],
                    "explicit_consent_confirmed": True,
                },
            )
            assert consult.status_code == 201
            req_id = consult.json()["id"]

            # 6. Lawyer accepts consultation, can download txt_id, CANNOT download pdf_id
            acc = await client.post(
                f"/api/v1/lawyers/consultations/{req_id}/respond",
                headers=l_headers,
                json={"decision": "ACCEPTED", "response_note": "Accepted consultation; reviewing gold invoice."},
            )
            assert acc.status_code == 200

            dl_allowed = await client.get(f"/api/v1/documents/{txt_id}/download", headers=l_headers)
            assert dl_allowed.status_code == 200
            dl_denied = await client.get(f"/api/v1/documents/{pdf_id}/download", headers=l_headers)
            assert dl_denied.status_code == 403

            # 7. Lawyer requests additional document from client
            ev_req = await client.post(
                f"/api/v1/cases/{case_id}/request-client-item",
                headers=l_headers,
                json={
                    "title": "Address Proof at Bengaluru Flat",
                    "evidence_category": "IDENTITY_FAMILY",
                    "explanation_for_client": "Needed for Section 19 Residence Order petition.",
                },
            )
            assert ev_req.status_code == 201

            # 8. Client revokes all lawyer access -> Lawyer immediately gets 403 FORBIDDEN on both case and txt_id!
            rev = await client.post(
                f"/api/v1/lawyers/permissions/cases/{case_id}/revoke",
                headers=c_headers,
                json={"lawyer_user_id": lawyer_user["id"]},
            )
            assert rev.status_code == 200
            assert (await client.get(f"/api/v1/cases/{case_id}", headers=l_headers)).status_code == 403
            assert (await client.get(f"/api/v1/documents/{txt_id}/download", headers=l_headers)).status_code == 403

    _run_async(_scenario())
