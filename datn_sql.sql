--
-- PostgreSQL database dump
--

-- Dumped from database version 15.13
-- Dumped by pg_dump version 15.13

-- Started on 2026-10-13 10:15:21

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 928 (class 1247 OID 57920)
-- Name: ccpstatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.ccpstatus AS ENUM (
    'pending',
    'pass_',
    'fail'
);


ALTER TYPE public.ccpstatus OWNER TO postgres;

--
-- TOC entry 880 (class 1247 OID 57703)
-- Name: materialtype; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.materialtype AS ENUM (
    'NVL',
    'BTP',
    'TP'
);


ALTER TYPE public.materialtype OWNER TO postgres;

--
-- TOC entry 952 (class 1247 OID 58092)
-- Name: movementtype; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.movementtype AS ENUM (
    'IN',
    'OUT'
);


ALTER TYPE public.movementtype OWNER TO postgres;

--
-- TOC entry 910 (class 1247 OID 57830)
-- Name: orderstatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.orderstatus AS ENUM (
    'draft',
    'approved',
    'running',
    'done',
    'cancelled'
);


ALTER TYPE public.orderstatus OWNER TO postgres;

--
-- TOC entry 913 (class 1247 OID 57842)
-- Name: ordertype; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.ordertype AS ENUM (
    'normal',
    'redistill'
);


ALTER TYPE public.ordertype OWNER TO postgres;

--
-- TOC entry 919 (class 1247 OID 57872)
-- Name: purchaserequeststatus; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.purchaserequeststatus AS ENUM (
    'pending',
    'approved',
    'ordered',
    'cancelled'
);


ALTER TYPE public.purchaserequeststatus OWNER TO postgres;

--
-- TOC entry 889 (class 1247 OID 57727)
-- Name: userrole; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.userrole AS ENUM (
    'admin',
    'thu_kho',
    'ky_thuat',
    'lab',
    'ql_nm',
    'attp'
);


ALTER TYPE public.userrole OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 214 (class 1259 OID 57697)
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO postgres;

--
-- TOC entry 224 (class 1259 OID 57758)
-- Name: assistant_query_logs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.assistant_query_logs (
    id integer NOT NULL,
    user_id integer NOT NULL,
    question text NOT NULL,
    tools_called text,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.assistant_query_logs OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 57757)
-- Name: assistant_query_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.assistant_query_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.assistant_query_logs_id_seq OWNER TO postgres;

--
-- TOC entry 3617 (class 0 OID 0)
-- Dependencies: 223
-- Name: assistant_query_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.assistant_query_logs_id_seq OWNED BY public.assistant_query_logs.id;


--
-- TOC entry 226 (class 1259 OID 57774)
-- Name: audit_logs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.audit_logs (
    id integer NOT NULL,
    user_id integer,
    action character varying(50) NOT NULL,
    entity character varying(50) NOT NULL,
    entity_id character varying(50),
    detail text,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.audit_logs OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 57773)
-- Name: audit_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.audit_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.audit_logs_id_seq OWNER TO postgres;

--
-- TOC entry 3618 (class 0 OID 0)
-- Dependencies: 225
-- Name: audit_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.audit_logs_id_seq OWNED BY public.audit_logs.id;


--
-- TOC entry 242 (class 1259 OID 57980)
-- Name: batch_status_histories; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.batch_status_histories (
    id integer NOT NULL,
    batch_id integer NOT NULL,
    from_status character varying(16),
    to_status character varying(16) NOT NULL,
    reason text,
    note text,
    changed_by_id integer NOT NULL,
    changed_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.batch_status_histories OWNER TO postgres;

--
-- TOC entry 241 (class 1259 OID 57979)
-- Name: batch_status_histories_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.batch_status_histories_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.batch_status_histories_id_seq OWNER TO postgres;

--
-- TOC entry 3619 (class 0 OID 0)
-- Dependencies: 241
-- Name: batch_status_histories_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.batch_status_histories_id_seq OWNED BY public.batch_status_histories.id;


--
-- TOC entry 228 (class 1259 OID 57789)
-- Name: corrective_actions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.corrective_actions (
    id integer NOT NULL,
    entity_type character varying(50) NOT NULL,
    entity_id integer NOT NULL,
    title character varying(200),
    source_type character varying(50),
    source_id integer,
    reason text NOT NULL,
    root_cause text,
    action_taken text,
    due_date date,
    disposition character varying(9),
    verification_note text,
    status character varying(30) NOT NULL,
    created_by_id integer NOT NULL,
    verified_by_id integer,
    verified_at timestamp without time zone,
    closed_by_id integer,
    closed_at timestamp without time zone,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.corrective_actions OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 57788)
-- Name: corrective_actions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.corrective_actions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.corrective_actions_id_seq OWNER TO postgres;

--
-- TOC entry 3620 (class 0 OID 0)
-- Dependencies: 227
-- Name: corrective_actions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.corrective_actions_id_seq OWNED BY public.corrective_actions.id;


--
-- TOC entry 230 (class 1259 OID 57816)
-- Name: gc_imports; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.gc_imports (
    id integer NOT NULL,
    filename character varying(255) NOT NULL,
    sha256 character varying(64) NOT NULL,
    row_count integer NOT NULL,
    imported_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.gc_imports OWNER TO postgres;

--
-- TOC entry 229 (class 1259 OID 57815)
-- Name: gc_imports_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.gc_imports_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.gc_imports_id_seq OWNER TO postgres;

--
-- TOC entry 3621 (class 0 OID 0)
-- Dependencies: 229
-- Name: gc_imports_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.gc_imports_id_seq OWNED BY public.gc_imports.id;


--
-- TOC entry 244 (class 1259 OID 58001)
-- Name: lab_tests; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.lab_tests (
    id integer NOT NULL,
    order_id integer,
    batch_id integer,
    test_type character varying(30) NOT NULL,
    gc_data text,
    c14 numeric(10,4),
    t_ca_percent numeric(8,3),
    result_status public.ccpstatus NOT NULL,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.lab_tests OWNER TO postgres;

--
-- TOC entry 243 (class 1259 OID 58000)
-- Name: lab_tests_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.lab_tests_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.lab_tests_id_seq OWNER TO postgres;

--
-- TOC entry 3622 (class 0 OID 0)
-- Dependencies: 243
-- Name: lab_tests_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.lab_tests_id_seq OWNED BY public.lab_tests.id;


--
-- TOC entry 246 (class 1259 OID 58026)
-- Name: material_reservations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.material_reservations (
    id integer NOT NULL,
    order_id integer NOT NULL,
    batch_id integer NOT NULL,
    quantity numeric(12,3) NOT NULL,
    status character varying(8) NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    updated_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.material_reservations OWNER TO postgres;

--
-- TOC entry 245 (class 1259 OID 58025)
-- Name: material_reservations_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.material_reservations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.material_reservations_id_seq OWNER TO postgres;

--
-- TOC entry 3623 (class 0 OID 0)
-- Dependencies: 245
-- Name: material_reservations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.material_reservations_id_seq OWNED BY public.material_reservations.id;


--
-- TOC entry 216 (class 1259 OID 57710)
-- Name: materials; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.materials (
    id integer NOT NULL,
    code character varying(50) NOT NULL,
    name character varying(200) NOT NULL,
    type public.materialtype NOT NULL,
    unit character varying(20) NOT NULL,
    min_stock numeric(12,3) NOT NULL,
    is_active boolean NOT NULL
);


ALTER TABLE public.materials OWNER TO postgres;

--
-- TOC entry 215 (class 1259 OID 57709)
-- Name: materials_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.materials_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.materials_id_seq OWNER TO postgres;

--
-- TOC entry 3624 (class 0 OID 0)
-- Dependencies: 215
-- Name: materials_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.materials_id_seq OWNED BY public.materials.id;


--
-- TOC entry 236 (class 1259 OID 57900)
-- Name: mixing_reports; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.mixing_reports (
    id integer NOT NULL,
    order_id integer NOT NULL,
    formula character varying(200),
    input_batches text,
    mixed_qty numeric(12,3) NOT NULL,
    notes text,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.mixing_reports OWNER TO postgres;

--
-- TOC entry 235 (class 1259 OID 57899)
-- Name: mixing_reports_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.mixing_reports_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.mixing_reports_id_seq OWNER TO postgres;

--
-- TOC entry 3625 (class 0 OID 0)
-- Dependencies: 235
-- Name: mixing_reports_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.mixing_reports_id_seq OWNED BY public.mixing_reports.id;


--
-- TOC entry 238 (class 1259 OID 57928)
-- Name: operation_records; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.operation_records (
    id integer NOT NULL,
    order_id integer NOT NULL,
    step character varying(50) NOT NULL,
    temperature numeric(8,2),
    pressure numeric(8,3),
    t_top numeric(8,2),
    t_ca_percent numeric(8,3),
    ccp2_status public.ccpstatus NOT NULL,
    notes text,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.operation_records OWNER TO postgres;

--
-- TOC entry 237 (class 1259 OID 57927)
-- Name: operation_records_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.operation_records_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.operation_records_id_seq OWNER TO postgres;

--
-- TOC entry 3626 (class 0 OID 0)
-- Dependencies: 237
-- Name: operation_records_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.operation_records_id_seq OWNED BY public.operation_records.id;


--
-- TOC entry 254 (class 1259 OID 58124)
-- Name: production_material_usages; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.production_material_usages (
    id integer NOT NULL,
    order_id integer NOT NULL,
    batch_id integer NOT NULL,
    quantity numeric(12,3) NOT NULL,
    movement_id integer
);


ALTER TABLE public.production_material_usages OWNER TO postgres;

--
-- TOC entry 253 (class 1259 OID 58123)
-- Name: production_material_usages_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.production_material_usages_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.production_material_usages_id_seq OWNER TO postgres;

--
-- TOC entry 3627 (class 0 OID 0)
-- Dependencies: 253
-- Name: production_material_usages_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.production_material_usages_id_seq OWNED BY public.production_material_usages.id;


--
-- TOC entry 232 (class 1259 OID 57848)
-- Name: production_orders; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.production_orders (
    id integer NOT NULL,
    order_no character varying(50) NOT NULL,
    product_material_id integer NOT NULL,
    planned_qty numeric(12,3) NOT NULL,
    actual_qty numeric(12,3),
    status public.orderstatus NOT NULL,
    order_type public.ordertype NOT NULL,
    output_batch_id integer,
    approved_by_id integer,
    approved_at timestamp without time zone,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    started_at timestamp without time zone,
    finished_at timestamp without time zone
);


ALTER TABLE public.production_orders OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 57847)
-- Name: production_orders_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.production_orders_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.production_orders_id_seq OWNER TO postgres;

--
-- TOC entry 3628 (class 0 OID 0)
-- Dependencies: 231
-- Name: production_orders_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.production_orders_id_seq OWNED BY public.production_orders.id;


--
-- TOC entry 234 (class 1259 OID 57882)
-- Name: purchase_requests; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.purchase_requests (
    id integer NOT NULL,
    material_id integer NOT NULL,
    requested_qty numeric(12,3) NOT NULL,
    reason character varying(200),
    status public.purchaserequeststatus NOT NULL,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.purchase_requests OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 57881)
-- Name: purchase_requests_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.purchase_requests_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.purchase_requests_id_seq OWNER TO postgres;

--
-- TOC entry 3629 (class 0 OID 0)
-- Dependencies: 233
-- Name: purchase_requests_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.purchase_requests_id_seq OWNED BY public.purchase_requests.id;


--
-- TOC entry 248 (class 1259 OID 58047)
-- Name: quality_approvals; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.quality_approvals (
    id integer NOT NULL,
    batch_id integer NOT NULL,
    submitted_by_id integer NOT NULL,
    approved_by_id integer,
    decision character varying(30),
    submitted_at timestamp without time zone DEFAULT now() NOT NULL,
    signed_at timestamp without time zone
);


ALTER TABLE public.quality_approvals OWNER TO postgres;

--
-- TOC entry 247 (class 1259 OID 58046)
-- Name: quality_approvals_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.quality_approvals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.quality_approvals_id_seq OWNER TO postgres;

--
-- TOC entry 3630 (class 0 OID 0)
-- Dependencies: 247
-- Name: quality_approvals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.quality_approvals_id_seq OWNED BY public.quality_approvals.id;


--
-- TOC entry 250 (class 1259 OID 58071)
-- Name: recall_simulations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.recall_simulations (
    id integer NOT NULL,
    batch_id integer NOT NULL,
    reason text NOT NULL,
    initiated_by_id integer NOT NULL,
    duration_ms integer,
    result_json text,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.recall_simulations OWNER TO postgres;

--
-- TOC entry 249 (class 1259 OID 58070)
-- Name: recall_simulations_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.recall_simulations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.recall_simulations_id_seq OWNER TO postgres;

--
-- TOC entry 3631 (class 0 OID 0)
-- Dependencies: 249
-- Name: recall_simulations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.recall_simulations_id_seq OWNED BY public.recall_simulations.id;


--
-- TOC entry 240 (class 1259 OID 57948)
-- Name: stock_batches; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.stock_batches (
    id integer NOT NULL,
    batch_no character varying(50) NOT NULL,
    material_id integer NOT NULL,
    supplier_id integer,
    warehouse_id integer NOT NULL,
    quantity numeric(12,3) NOT NULL,
    ccp1_c14 numeric(10,4),
    ccp1_status public.ccpstatus NOT NULL,
    quality_status character varying(16) DEFAULT 'quarantine'::character varying NOT NULL,
    mfg_date date,
    expiry_date date,
    source_order_id integer,
    receipt_note text,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.stock_batches OWNER TO postgres;

--
-- TOC entry 239 (class 1259 OID 57947)
-- Name: stock_batches_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.stock_batches_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.stock_batches_id_seq OWNER TO postgres;

--
-- TOC entry 3632 (class 0 OID 0)
-- Dependencies: 239
-- Name: stock_batches_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.stock_batches_id_seq OWNED BY public.stock_batches.id;


--
-- TOC entry 252 (class 1259 OID 58098)
-- Name: stock_movements; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.stock_movements (
    id integer NOT NULL,
    movement_type public.movementtype NOT NULL,
    batch_id integer NOT NULL,
    quantity numeric(12,3) NOT NULL,
    reference_no character varying(50) NOT NULL,
    production_order_id integer,
    notes text,
    created_by_id integer NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.stock_movements OWNER TO postgres;

--
-- TOC entry 251 (class 1259 OID 58097)
-- Name: stock_movements_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.stock_movements_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.stock_movements_id_seq OWNER TO postgres;

--
-- TOC entry 3633 (class 0 OID 0)
-- Dependencies: 251
-- Name: stock_movements_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.stock_movements_id_seq OWNED BY public.stock_movements.id;


--
-- TOC entry 218 (class 1259 OID 57718)
-- Name: suppliers; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.suppliers (
    id integer NOT NULL,
    code character varying(50) NOT NULL,
    name character varying(200) NOT NULL,
    contact character varying(200),
    is_active boolean NOT NULL
);


ALTER TABLE public.suppliers OWNER TO postgres;

--
-- TOC entry 217 (class 1259 OID 57717)
-- Name: suppliers_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.suppliers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.suppliers_id_seq OWNER TO postgres;

--
-- TOC entry 3634 (class 0 OID 0)
-- Dependencies: 217
-- Name: suppliers_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.suppliers_id_seq OWNED BY public.suppliers.id;


--
-- TOC entry 220 (class 1259 OID 57740)
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    username character varying(50) NOT NULL,
    password_hash character varying(255) NOT NULL,
    full_name character varying(100) NOT NULL,
    role public.userrole NOT NULL,
    is_active boolean NOT NULL,
    created_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 57739)
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.users_id_seq OWNER TO postgres;

--
-- TOC entry 3635 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- TOC entry 222 (class 1259 OID 57749)
-- Name: warehouses; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.warehouses (
    id integer NOT NULL,
    code character varying(50) NOT NULL,
    name character varying(100) NOT NULL,
    is_active boolean NOT NULL
);


ALTER TABLE public.warehouses OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 57748)
-- Name: warehouses_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.warehouses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.warehouses_id_seq OWNER TO postgres;

--
-- TOC entry 3636 (class 0 OID 0)
-- Dependencies: 221
-- Name: warehouses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.warehouses_id_seq OWNED BY public.warehouses.id;


--
-- TOC entry 3298 (class 2604 OID 57761)
-- Name: assistant_query_logs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.assistant_query_logs ALTER COLUMN id SET DEFAULT nextval('public.assistant_query_logs_id_seq'::regclass);


--
-- TOC entry 3300 (class 2604 OID 57777)
-- Name: audit_logs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.audit_logs ALTER COLUMN id SET DEFAULT nextval('public.audit_logs_id_seq'::regclass);


--
-- TOC entry 3317 (class 2604 OID 57983)
-- Name: batch_status_histories id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.batch_status_histories ALTER COLUMN id SET DEFAULT nextval('public.batch_status_histories_id_seq'::regclass);


--
-- TOC entry 3302 (class 2604 OID 57792)
-- Name: corrective_actions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.corrective_actions ALTER COLUMN id SET DEFAULT nextval('public.corrective_actions_id_seq'::regclass);


--
-- TOC entry 3304 (class 2604 OID 57819)
-- Name: gc_imports id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.gc_imports ALTER COLUMN id SET DEFAULT nextval('public.gc_imports_id_seq'::regclass);


--
-- TOC entry 3319 (class 2604 OID 58004)
-- Name: lab_tests id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.lab_tests ALTER COLUMN id SET DEFAULT nextval('public.lab_tests_id_seq'::regclass);


--
-- TOC entry 3321 (class 2604 OID 58029)
-- Name: material_reservations id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.material_reservations ALTER COLUMN id SET DEFAULT nextval('public.material_reservations_id_seq'::regclass);


--
-- TOC entry 3293 (class 2604 OID 57713)
-- Name: materials id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.materials ALTER COLUMN id SET DEFAULT nextval('public.materials_id_seq'::regclass);


--
-- TOC entry 3310 (class 2604 OID 57903)
-- Name: mixing_reports id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mixing_reports ALTER COLUMN id SET DEFAULT nextval('public.mixing_reports_id_seq'::regclass);


--
-- TOC entry 3312 (class 2604 OID 57931)
-- Name: operation_records id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.operation_records ALTER COLUMN id SET DEFAULT nextval('public.operation_records_id_seq'::regclass);


--
-- TOC entry 3330 (class 2604 OID 58127)
-- Name: production_material_usages id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_material_usages ALTER COLUMN id SET DEFAULT nextval('public.production_material_usages_id_seq'::regclass);


--
-- TOC entry 3306 (class 2604 OID 57851)
-- Name: production_orders id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders ALTER COLUMN id SET DEFAULT nextval('public.production_orders_id_seq'::regclass);


--
-- TOC entry 3308 (class 2604 OID 57885)
-- Name: purchase_requests id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.purchase_requests ALTER COLUMN id SET DEFAULT nextval('public.purchase_requests_id_seq'::regclass);


--
-- TOC entry 3324 (class 2604 OID 58050)
-- Name: quality_approvals id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.quality_approvals ALTER COLUMN id SET DEFAULT nextval('public.quality_approvals_id_seq'::regclass);


--
-- TOC entry 3326 (class 2604 OID 58074)
-- Name: recall_simulations id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recall_simulations ALTER COLUMN id SET DEFAULT nextval('public.recall_simulations_id_seq'::regclass);


--
-- TOC entry 3314 (class 2604 OID 57951)
-- Name: stock_batches id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches ALTER COLUMN id SET DEFAULT nextval('public.stock_batches_id_seq'::regclass);


--
-- TOC entry 3328 (class 2604 OID 58101)
-- Name: stock_movements id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_movements ALTER COLUMN id SET DEFAULT nextval('public.stock_movements_id_seq'::regclass);


--
-- TOC entry 3294 (class 2604 OID 57721)
-- Name: suppliers id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.suppliers ALTER COLUMN id SET DEFAULT nextval('public.suppliers_id_seq'::regclass);


--
-- TOC entry 3295 (class 2604 OID 57743)
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- TOC entry 3297 (class 2604 OID 57752)
-- Name: warehouses id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.warehouses ALTER COLUMN id SET DEFAULT nextval('public.warehouses_id_seq'::regclass);


--
-- TOC entry 3571 (class 0 OID 57697)
-- Dependencies: 214
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.alembic_version (version_num) FROM stdin;
dcc79cce7fb4
\.


--
-- TOC entry 3581 (class 0 OID 57758)
-- Dependencies: 224
-- Data for Name: assistant_query_logs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.assistant_query_logs (id, user_id, question, tools_called, created_at) FROM stdin;
\.


--
-- TOC entry 3583 (class 0 OID 57774)
-- Dependencies: 226
-- Data for Name: audit_logs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.audit_logs (id, user_id, action, entity, entity_id, detail, created_at) FROM stdin;
\.


--
-- TOC entry 3599 (class 0 OID 57980)
-- Dependencies: 242
-- Data for Name: batch_status_histories; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.batch_status_histories (id, batch_id, from_status, to_status, reason, note, changed_by_id, changed_at) FROM stdin;
\.


--
-- TOC entry 3585 (class 0 OID 57789)
-- Dependencies: 228
-- Data for Name: corrective_actions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.corrective_actions (id, entity_type, entity_id, title, source_type, source_id, reason, root_cause, action_taken, due_date, disposition, verification_note, status, created_by_id, verified_by_id, verified_at, closed_by_id, closed_at, created_at) FROM stdin;
\.


--
-- TOC entry 3587 (class 0 OID 57816)
-- Dependencies: 230
-- Data for Name: gc_imports; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.gc_imports (id, filename, sha256, row_count, imported_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3601 (class 0 OID 58001)
-- Dependencies: 244
-- Data for Name: lab_tests; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.lab_tests (id, order_id, batch_id, test_type, gc_data, c14, t_ca_percent, result_status, created_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3603 (class 0 OID 58026)
-- Dependencies: 246
-- Data for Name: material_reservations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.material_reservations (id, order_id, batch_id, quantity, status, created_at, updated_at) FROM stdin;
\.


--
-- TOC entry 3573 (class 0 OID 57710)
-- Dependencies: 216
-- Data for Name: materials; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.materials (id, code, name, type, unit, min_stock, is_active) FROM stdin;
1	NVL-QUE	Tinh dầu quế (cassia oil)	NVL	kg	100.000	t
2	TP-TCA	t-Cinnamic Aldehyde	TP	kg	50.000	t
3	BTP-THO	Thanh pham tho (BTP chung cat lai)	BTP	kg	20.000	t
6	NVL-PG-CONCUR	NVL concurrency test	NVL	kg	0.000	t
7	TP-PG-CONCUR	TP concurrency test	TP	kg	0.000	t
\.


--
-- TOC entry 3593 (class 0 OID 57900)
-- Dependencies: 236
-- Data for Name: mixing_reports; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.mixing_reports (id, order_id, formula, input_batches, mixed_qty, notes, created_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3595 (class 0 OID 57928)
-- Dependencies: 238
-- Data for Name: operation_records; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.operation_records (id, order_id, step, temperature, pressure, t_top, t_ca_percent, ccp2_status, notes, created_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3611 (class 0 OID 58124)
-- Dependencies: 254
-- Data for Name: production_material_usages; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.production_material_usages (id, order_id, batch_id, quantity, movement_id) FROM stdin;
\.


--
-- TOC entry 3589 (class 0 OID 57848)
-- Dependencies: 232
-- Data for Name: production_orders; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.production_orders (id, order_no, product_material_id, planned_qty, actual_qty, status, order_type, output_batch_id, approved_by_id, approved_at, created_by_id, created_at, started_at, finished_at) FROM stdin;
2	SX-PG-CONCUR-1	7	8.000	\N	draft	normal	\N	\N	\N	1	2026-07-18 03:41:44.348393	\N	\N
3	SX-PG-CONCUR-2	7	8.000	\N	draft	normal	\N	\N	\N	1	2026-07-18 03:41:44.348393	\N	\N
\.


--
-- TOC entry 3591 (class 0 OID 57882)
-- Dependencies: 234
-- Data for Name: purchase_requests; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.purchase_requests (id, material_id, requested_qty, reason, status, created_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3605 (class 0 OID 58047)
-- Dependencies: 248
-- Data for Name: quality_approvals; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.quality_approvals (id, batch_id, submitted_by_id, approved_by_id, decision, submitted_at, signed_at) FROM stdin;
\.


--
-- TOC entry 3607 (class 0 OID 58071)
-- Dependencies: 250
-- Data for Name: recall_simulations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.recall_simulations (id, batch_id, reason, initiated_by_id, duration_ms, result_json, created_at) FROM stdin;
\.


--
-- TOC entry 3597 (class 0 OID 57948)
-- Dependencies: 240
-- Data for Name: stock_batches; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.stock_batches (id, batch_no, material_id, supplier_id, warehouse_id, quantity, ccp1_c14, ccp1_status, quality_status, mfg_date, expiry_date, source_order_id, receipt_note, created_at) FROM stdin;
2	PG-CONCUR-001	6	\N	1	10.000	\N	pass_	released	\N	2026-08-17	\N	\N	2026-07-18 03:41:44.348393
\.


--
-- TOC entry 3609 (class 0 OID 58098)
-- Dependencies: 252
-- Data for Name: stock_movements; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.stock_movements (id, movement_type, batch_id, quantity, reference_no, production_order_id, notes, created_by_id, created_at) FROM stdin;
\.


--
-- TOC entry 3575 (class 0 OID 57718)
-- Dependencies: 218
-- Data for Name: suppliers; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.suppliers (id, code, name, contact, is_active) FROM stdin;
1	NCC-001	Nhà cung cấp dầu quế mẫu	demo@supplier.local	t
\.


--
-- TOC entry 3577 (class 0 OID 57740)
-- Dependencies: 220
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, username, password_hash, full_name, role, is_active, created_at) FROM stdin;
1	admin	$2b$12$IbfLePnzMZcUsND8HaztluJCRlFOHUKjWUnwtM7fyNaI68Ifl7Jaq	Quản trị	admin	t	2026-07-18 01:47:14.956195
2	thu_kho	$2b$12$lyl1iQoshmETBYyswx/td.FOpyWnOSuLoZYpM5tYPK.P4WzXX3r9C	Thủ kho	thu_kho	t	2026-07-18 01:47:14.956195
3	ky_thuat	$2b$12$bh1EHrPWv4hAKYZ7tt6sZeqckMG4evXWbh8gomyv4POAI1Y0MFGCi	Kỹ thuật	ky_thuat	t	2026-07-18 01:47:14.956195
4	lab	$2b$12$iWtV/suKfgRrQapT4LNoee.dmeA6237VGNBm/pCZRqn7TBCuvY3DO	Phòng Lab	lab	t	2026-07-18 01:47:14.956195
5	attp	$2b$12$nLCrIXYhNSmWDQEEWs0qQuSAZRBTwaohX5nGFuuvWw2EigdLpHWCK	ATTP	attp	t	2026-07-18 01:47:14.956195
6	ql_nm	$2b$12$RkbAIiAm9zsWvm0C46Gf4.6zDVCG60mXT44TYuuVIvbrsb4YXGyUe	Quản lý NM	ql_nm	t	2026-07-18 01:47:14.956195
\.


--
-- TOC entry 3579 (class 0 OID 57749)
-- Dependencies: 222
-- Data for Name: warehouses; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.warehouses (id, code, name, is_active) FROM stdin;
1	KHO-NVL	Kho nguyên liệu	t
\.


--
-- TOC entry 3637 (class 0 OID 0)
-- Dependencies: 223
-- Name: assistant_query_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.assistant_query_logs_id_seq', 1, false);


--
-- TOC entry 3638 (class 0 OID 0)
-- Dependencies: 225
-- Name: audit_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.audit_logs_id_seq', 1, false);


--
-- TOC entry 3639 (class 0 OID 0)
-- Dependencies: 241
-- Name: batch_status_histories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.batch_status_histories_id_seq', 1, false);


--
-- TOC entry 3640 (class 0 OID 0)
-- Dependencies: 227
-- Name: corrective_actions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.corrective_actions_id_seq', 1, false);


--
-- TOC entry 3641 (class 0 OID 0)
-- Dependencies: 229
-- Name: gc_imports_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.gc_imports_id_seq', 1, false);


--
-- TOC entry 3642 (class 0 OID 0)
-- Dependencies: 243
-- Name: lab_tests_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.lab_tests_id_seq', 1, false);


--
-- TOC entry 3643 (class 0 OID 0)
-- Dependencies: 245
-- Name: material_reservations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.material_reservations_id_seq', 1, true);


--
-- TOC entry 3644 (class 0 OID 0)
-- Dependencies: 215
-- Name: materials_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.materials_id_seq', 7, true);


--
-- TOC entry 3645 (class 0 OID 0)
-- Dependencies: 235
-- Name: mixing_reports_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.mixing_reports_id_seq', 1, false);


--
-- TOC entry 3646 (class 0 OID 0)
-- Dependencies: 237
-- Name: operation_records_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.operation_records_id_seq', 1, false);


--
-- TOC entry 3647 (class 0 OID 0)
-- Dependencies: 253
-- Name: production_material_usages_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.production_material_usages_id_seq', 1, false);


--
-- TOC entry 3648 (class 0 OID 0)
-- Dependencies: 231
-- Name: production_orders_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.production_orders_id_seq', 3, true);


--
-- TOC entry 3649 (class 0 OID 0)
-- Dependencies: 233
-- Name: purchase_requests_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.purchase_requests_id_seq', 1, false);


--
-- TOC entry 3650 (class 0 OID 0)
-- Dependencies: 247
-- Name: quality_approvals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.quality_approvals_id_seq', 1, false);


--
-- TOC entry 3651 (class 0 OID 0)
-- Dependencies: 249
-- Name: recall_simulations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.recall_simulations_id_seq', 1, false);


--
-- TOC entry 3652 (class 0 OID 0)
-- Dependencies: 239
-- Name: stock_batches_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.stock_batches_id_seq', 2, true);


--
-- TOC entry 3653 (class 0 OID 0)
-- Dependencies: 251
-- Name: stock_movements_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.stock_movements_id_seq', 1, false);


--
-- TOC entry 3654 (class 0 OID 0)
-- Dependencies: 217
-- Name: suppliers_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.suppliers_id_seq', 1, true);


--
-- TOC entry 3655 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 6, true);


--
-- TOC entry 3656 (class 0 OID 0)
-- Dependencies: 221
-- Name: warehouses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.warehouses_id_seq', 1, true);


--
-- TOC entry 3332 (class 2606 OID 57701)
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- TOC entry 3348 (class 2606 OID 57766)
-- Name: assistant_query_logs assistant_query_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.assistant_query_logs
    ADD CONSTRAINT assistant_query_logs_pkey PRIMARY KEY (id);


--
-- TOC entry 3351 (class 2606 OID 57782)
-- Name: audit_logs audit_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_pkey PRIMARY KEY (id);


--
-- TOC entry 3372 (class 2606 OID 57988)
-- Name: batch_status_histories batch_status_histories_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.batch_status_histories
    ADD CONSTRAINT batch_status_histories_pkey PRIMARY KEY (id);


--
-- TOC entry 3353 (class 2606 OID 57797)
-- Name: corrective_actions corrective_actions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.corrective_actions
    ADD CONSTRAINT corrective_actions_pkey PRIMARY KEY (id);


--
-- TOC entry 3357 (class 2606 OID 57822)
-- Name: gc_imports gc_imports_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.gc_imports
    ADD CONSTRAINT gc_imports_pkey PRIMARY KEY (id);


--
-- TOC entry 3375 (class 2606 OID 58009)
-- Name: lab_tests lab_tests_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.lab_tests
    ADD CONSTRAINT lab_tests_pkey PRIMARY KEY (id);


--
-- TOC entry 3379 (class 2606 OID 58033)
-- Name: material_reservations material_reservations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.material_reservations
    ADD CONSTRAINT material_reservations_pkey PRIMARY KEY (id);


--
-- TOC entry 3335 (class 2606 OID 57715)
-- Name: materials materials_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.materials
    ADD CONSTRAINT materials_pkey PRIMARY KEY (id);


--
-- TOC entry 3365 (class 2606 OID 57908)
-- Name: mixing_reports mixing_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mixing_reports
    ADD CONSTRAINT mixing_reports_pkey PRIMARY KEY (id);


--
-- TOC entry 3367 (class 2606 OID 57936)
-- Name: operation_records operation_records_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.operation_records
    ADD CONSTRAINT operation_records_pkey PRIMARY KEY (id);


--
-- TOC entry 3390 (class 2606 OID 58129)
-- Name: production_material_usages production_material_usages_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_material_usages
    ADD CONSTRAINT production_material_usages_pkey PRIMARY KEY (id);


--
-- TOC entry 3361 (class 2606 OID 57854)
-- Name: production_orders production_orders_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders
    ADD CONSTRAINT production_orders_pkey PRIMARY KEY (id);


--
-- TOC entry 3363 (class 2606 OID 57888)
-- Name: purchase_requests purchase_requests_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.purchase_requests
    ADD CONSTRAINT purchase_requests_pkey PRIMARY KEY (id);


--
-- TOC entry 3382 (class 2606 OID 58053)
-- Name: quality_approvals quality_approvals_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.quality_approvals
    ADD CONSTRAINT quality_approvals_pkey PRIMARY KEY (id);


--
-- TOC entry 3385 (class 2606 OID 58079)
-- Name: recall_simulations recall_simulations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recall_simulations
    ADD CONSTRAINT recall_simulations_pkey PRIMARY KEY (id);


--
-- TOC entry 3370 (class 2606 OID 57957)
-- Name: stock_batches stock_batches_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches
    ADD CONSTRAINT stock_batches_pkey PRIMARY KEY (id);


--
-- TOC entry 3388 (class 2606 OID 58106)
-- Name: stock_movements stock_movements_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_movements
    ADD CONSTRAINT stock_movements_pkey PRIMARY KEY (id);


--
-- TOC entry 3337 (class 2606 OID 57725)
-- Name: suppliers suppliers_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.suppliers
    ADD CONSTRAINT suppliers_code_key UNIQUE (code);


--
-- TOC entry 3339 (class 2606 OID 57723)
-- Name: suppliers suppliers_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.suppliers
    ADD CONSTRAINT suppliers_pkey PRIMARY KEY (id);


--
-- TOC entry 3342 (class 2606 OID 57746)
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- TOC entry 3344 (class 2606 OID 57756)
-- Name: warehouses warehouses_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.warehouses
    ADD CONSTRAINT warehouses_code_key UNIQUE (code);


--
-- TOC entry 3346 (class 2606 OID 57754)
-- Name: warehouses warehouses_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.warehouses
    ADD CONSTRAINT warehouses_pkey PRIMARY KEY (id);


--
-- TOC entry 3349 (class 1259 OID 57772)
-- Name: ix_assistant_query_logs_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_assistant_query_logs_user_id ON public.assistant_query_logs USING btree (user_id);


--
-- TOC entry 3373 (class 1259 OID 57999)
-- Name: ix_batch_status_histories_batch_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_batch_status_histories_batch_id ON public.batch_status_histories USING btree (batch_id);


--
-- TOC entry 3354 (class 1259 OID 57814)
-- Name: ix_corrective_actions_source_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_corrective_actions_source_id ON public.corrective_actions USING btree (source_id);


--
-- TOC entry 3355 (class 1259 OID 57813)
-- Name: ix_corrective_actions_source_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_corrective_actions_source_type ON public.corrective_actions USING btree (source_type);


--
-- TOC entry 3358 (class 1259 OID 57828)
-- Name: ix_gc_imports_sha256; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_gc_imports_sha256 ON public.gc_imports USING btree (sha256);


--
-- TOC entry 3376 (class 1259 OID 58044)
-- Name: ix_material_reservations_batch_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_material_reservations_batch_id ON public.material_reservations USING btree (batch_id);


--
-- TOC entry 3377 (class 1259 OID 58045)
-- Name: ix_material_reservations_order_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_material_reservations_order_id ON public.material_reservations USING btree (order_id);


--
-- TOC entry 3333 (class 1259 OID 57716)
-- Name: ix_materials_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_materials_code ON public.materials USING btree (code);


--
-- TOC entry 3359 (class 1259 OID 57870)
-- Name: ix_production_orders_order_no; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_production_orders_order_no ON public.production_orders USING btree (order_no);


--
-- TOC entry 3380 (class 1259 OID 58069)
-- Name: ix_quality_approvals_batch_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_quality_approvals_batch_id ON public.quality_approvals USING btree (batch_id);


--
-- TOC entry 3383 (class 1259 OID 58090)
-- Name: ix_recall_simulations_batch_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_recall_simulations_batch_id ON public.recall_simulations USING btree (batch_id);


--
-- TOC entry 3368 (class 1259 OID 57978)
-- Name: ix_stock_batches_batch_no; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_stock_batches_batch_no ON public.stock_batches USING btree (batch_no);


--
-- TOC entry 3386 (class 1259 OID 58122)
-- Name: ix_stock_movements_reference_no; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_stock_movements_reference_no ON public.stock_movements USING btree (reference_no);


--
-- TOC entry 3340 (class 1259 OID 57747)
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_username ON public.users USING btree (username);


--
-- TOC entry 3391 (class 2606 OID 57767)
-- Name: assistant_query_logs assistant_query_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.assistant_query_logs
    ADD CONSTRAINT assistant_query_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- TOC entry 3392 (class 2606 OID 57783)
-- Name: audit_logs audit_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- TOC entry 3411 (class 2606 OID 57989)
-- Name: batch_status_histories batch_status_histories_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.batch_status_histories
    ADD CONSTRAINT batch_status_histories_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3412 (class 2606 OID 57994)
-- Name: batch_status_histories batch_status_histories_changed_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.batch_status_histories
    ADD CONSTRAINT batch_status_histories_changed_by_id_fkey FOREIGN KEY (changed_by_id) REFERENCES public.users(id);


--
-- TOC entry 3393 (class 2606 OID 57808)
-- Name: corrective_actions corrective_actions_closed_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.corrective_actions
    ADD CONSTRAINT corrective_actions_closed_by_id_fkey FOREIGN KEY (closed_by_id) REFERENCES public.users(id);


--
-- TOC entry 3394 (class 2606 OID 57798)
-- Name: corrective_actions corrective_actions_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.corrective_actions
    ADD CONSTRAINT corrective_actions_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3395 (class 2606 OID 57803)
-- Name: corrective_actions corrective_actions_verified_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.corrective_actions
    ADD CONSTRAINT corrective_actions_verified_by_id_fkey FOREIGN KEY (verified_by_id) REFERENCES public.users(id);


--
-- TOC entry 3397 (class 2606 OID 58145)
-- Name: production_orders fk_production_orders_output_batch_id; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders
    ADD CONSTRAINT fk_production_orders_output_batch_id FOREIGN KEY (output_batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3396 (class 2606 OID 57823)
-- Name: gc_imports gc_imports_imported_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.gc_imports
    ADD CONSTRAINT gc_imports_imported_by_id_fkey FOREIGN KEY (imported_by_id) REFERENCES public.users(id);


--
-- TOC entry 3413 (class 2606 OID 58015)
-- Name: lab_tests lab_tests_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.lab_tests
    ADD CONSTRAINT lab_tests_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3414 (class 2606 OID 58020)
-- Name: lab_tests lab_tests_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.lab_tests
    ADD CONSTRAINT lab_tests_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3415 (class 2606 OID 58010)
-- Name: lab_tests lab_tests_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.lab_tests
    ADD CONSTRAINT lab_tests_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3416 (class 2606 OID 58039)
-- Name: material_reservations material_reservations_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.material_reservations
    ADD CONSTRAINT material_reservations_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3417 (class 2606 OID 58034)
-- Name: material_reservations material_reservations_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.material_reservations
    ADD CONSTRAINT material_reservations_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3403 (class 2606 OID 57914)
-- Name: mixing_reports mixing_reports_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mixing_reports
    ADD CONSTRAINT mixing_reports_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3404 (class 2606 OID 57909)
-- Name: mixing_reports mixing_reports_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mixing_reports
    ADD CONSTRAINT mixing_reports_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3405 (class 2606 OID 57942)
-- Name: operation_records operation_records_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.operation_records
    ADD CONSTRAINT operation_records_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3406 (class 2606 OID 57937)
-- Name: operation_records operation_records_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.operation_records
    ADD CONSTRAINT operation_records_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3426 (class 2606 OID 58135)
-- Name: production_material_usages production_material_usages_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_material_usages
    ADD CONSTRAINT production_material_usages_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3427 (class 2606 OID 58140)
-- Name: production_material_usages production_material_usages_movement_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_material_usages
    ADD CONSTRAINT production_material_usages_movement_id_fkey FOREIGN KEY (movement_id) REFERENCES public.stock_movements(id);


--
-- TOC entry 3428 (class 2606 OID 58130)
-- Name: production_material_usages production_material_usages_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_material_usages
    ADD CONSTRAINT production_material_usages_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3398 (class 2606 OID 57860)
-- Name: production_orders production_orders_approved_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders
    ADD CONSTRAINT production_orders_approved_by_id_fkey FOREIGN KEY (approved_by_id) REFERENCES public.users(id);


--
-- TOC entry 3399 (class 2606 OID 57865)
-- Name: production_orders production_orders_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders
    ADD CONSTRAINT production_orders_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3400 (class 2606 OID 57855)
-- Name: production_orders production_orders_product_material_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.production_orders
    ADD CONSTRAINT production_orders_product_material_id_fkey FOREIGN KEY (product_material_id) REFERENCES public.materials(id);


--
-- TOC entry 3401 (class 2606 OID 57894)
-- Name: purchase_requests purchase_requests_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.purchase_requests
    ADD CONSTRAINT purchase_requests_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3402 (class 2606 OID 57889)
-- Name: purchase_requests purchase_requests_material_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.purchase_requests
    ADD CONSTRAINT purchase_requests_material_id_fkey FOREIGN KEY (material_id) REFERENCES public.materials(id);


--
-- TOC entry 3418 (class 2606 OID 58064)
-- Name: quality_approvals quality_approvals_approved_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.quality_approvals
    ADD CONSTRAINT quality_approvals_approved_by_id_fkey FOREIGN KEY (approved_by_id) REFERENCES public.users(id);


--
-- TOC entry 3419 (class 2606 OID 58054)
-- Name: quality_approvals quality_approvals_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.quality_approvals
    ADD CONSTRAINT quality_approvals_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3420 (class 2606 OID 58059)
-- Name: quality_approvals quality_approvals_submitted_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.quality_approvals
    ADD CONSTRAINT quality_approvals_submitted_by_id_fkey FOREIGN KEY (submitted_by_id) REFERENCES public.users(id);


--
-- TOC entry 3421 (class 2606 OID 58080)
-- Name: recall_simulations recall_simulations_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recall_simulations
    ADD CONSTRAINT recall_simulations_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3422 (class 2606 OID 58085)
-- Name: recall_simulations recall_simulations_initiated_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recall_simulations
    ADD CONSTRAINT recall_simulations_initiated_by_id_fkey FOREIGN KEY (initiated_by_id) REFERENCES public.users(id);


--
-- TOC entry 3407 (class 2606 OID 57958)
-- Name: stock_batches stock_batches_material_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches
    ADD CONSTRAINT stock_batches_material_id_fkey FOREIGN KEY (material_id) REFERENCES public.materials(id);


--
-- TOC entry 3408 (class 2606 OID 57973)
-- Name: stock_batches stock_batches_source_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches
    ADD CONSTRAINT stock_batches_source_order_id_fkey FOREIGN KEY (source_order_id) REFERENCES public.production_orders(id);


--
-- TOC entry 3409 (class 2606 OID 57963)
-- Name: stock_batches stock_batches_supplier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches
    ADD CONSTRAINT stock_batches_supplier_id_fkey FOREIGN KEY (supplier_id) REFERENCES public.suppliers(id);


--
-- TOC entry 3410 (class 2606 OID 57968)
-- Name: stock_batches stock_batches_warehouse_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_batches
    ADD CONSTRAINT stock_batches_warehouse_id_fkey FOREIGN KEY (warehouse_id) REFERENCES public.warehouses(id);


--
-- TOC entry 3423 (class 2606 OID 58107)
-- Name: stock_movements stock_movements_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_movements
    ADD CONSTRAINT stock_movements_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES public.stock_batches(id);


--
-- TOC entry 3424 (class 2606 OID 58117)
-- Name: stock_movements stock_movements_created_by_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_movements
    ADD CONSTRAINT stock_movements_created_by_id_fkey FOREIGN KEY (created_by_id) REFERENCES public.users(id);


--
-- TOC entry 3425 (class 2606 OID 58112)
-- Name: stock_movements stock_movements_production_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.stock_movements
    ADD CONSTRAINT stock_movements_production_order_id_fkey FOREIGN KEY (production_order_id) REFERENCES public.production_orders(id);


-- Completed on 2026-10-13 10:15:22

--
-- PostgreSQL database dump complete
--

