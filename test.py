import asyncio

from src.factories import LLMProvider, get_default_client, get_llm_client

# ============================================================================
# SYNC TESTS (Simple Blocking Tests)
# ============================================================================


def test_sync_invoke():
    """Test basic synchronous invoke"""
    print("\n📝 TEST 1: Sync Invoke (Single Response)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    response = client.invoke("What is Python in 1 sentence?")
    print(f"✅ Response: {response[:150]}...\n")


def test_sync_stream():
    """Test synchronous streaming"""
    print("\n📝 TEST 2: Sync Stream (Piece by Piece)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    print("Response: ", end="", flush=True)

    for chunk in client.stream("Tell me one fact about AI"):
        print(chunk, end="", flush=True)

    print("\n✅ Streaming complete\n")


def test_sync_context_manager():
    """Test synchronous context manager (auto cleanup)"""
    print("\n📝 TEST 3: Sync with Context Manager (Auto Cleanup)")
    print("=" * 60)

    with get_llm_client(LLMProvider.GROQ, use_cache=False) as client:
        response = client.invoke("What is machine learning?")
        print(f"✅ Response: {response[:150]}...")

    print("✅ Cleanup automatic\n")


# ============================================================================
# ASYNC TESTS (Non-Blocking Tests)
# ============================================================================


async def test_async_ainvoke():
    """Test basic asynchronous invoke"""
    print("\n🚀 TEST 4: Async Invoke (Single Response)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    response = await client.ainvoke("What is deep learning in 1 sentence?")
    print(f"✅ Response: {response[:150]}...")
    await client.acleanup()
    print("✅ Cleanup done\n")


async def test_async_astream():
    """Test asynchronous streaming"""
    print("\n🚀 TEST 5: Async Stream (Piece by Piece)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    print("Response: ", end="", flush=True)

    async for chunk in client.astream("Tell me one fact about Python"):
        print(chunk, end="", flush=True)

    await client.acleanup()
    print("\n✅ Streaming complete\n")


async def test_async_context_manager():
    """Test asynchronous context manager (auto cleanup)"""
    print("\n🚀 TEST 6: Async with Context Manager (Auto Cleanup)")
    print("=" * 60)

    async with get_llm_client(LLMProvider.GROQ, use_cache=False) as client:
        response = await client.ainvoke("What is NLP?")
        print(f"✅ Response: {response[:150]}...")

    print("✅ Cleanup automatic\n")


async def test_concurrent_requests():
    """Test multiple async requests at the same time"""
    print("\n🚀 TEST 7: Concurrent Requests (Multiple at Once)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)

    questions = [
        "What is AI?",
        "What is ML?",
        "What is DL?",
    ]

    print("Running 3 requests in parallel...")
    responses = await asyncio.gather(*[client.ainvoke(q) for q in questions])

    for q, r in zip(questions, responses):
        print(f"Q: {q} → A: {r[:80]}...")

    await client.acleanup()
    print("✅ All requests done in parallel\n")


# ============================================================================
# BACKWARD COMPATIBILITY TEST
# ============================================================================


def test_backward_compat_generate():
    """Test old generate() method still works"""
    print("\n📝 TEST 8: Backward Compatibility (Old generate() Method)")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    response = client.generate("What is the answer to life?")
    print(f"✅ Old method still works: {response[:150]}...\n")


# ============================================================================
# SIMPLE PROPERTIES TEST
# ============================================================================


def test_properties():
    """Test adapter properties"""
    print("\n📝 TEST 9: Adapter Properties")
    print("=" * 60)

    client = get_llm_client(LLMProvider.GROQ, use_cache=False)
    print(f"Supports sync: {client.sync}")
    print(f"Supports async: {client.async_mode}")
    print("✅ Properties working\n")


# ============================================================================
# DEFAULT CLIENT TEST
# ============================================================================


def test_default_client():
    """Test default client selection"""
    print("\n📝 TEST 10: Default Client")
    print("=" * 60)

    default_client = get_default_client()
    response = default_client.invoke("Say hello")
    print(f"✅ Default client: {response[:100]}...\n")


# ============================================================================
# MAIN - Run All Tests
# ============================================================================


def main():
    print("\n" + "=" * 60)
    print("🧪 LLM CLIENT TEST SUITE - SYNC & ASYNC")
    print("=" * 60)

    # ===== SYNC TESTS (Non-async) =====
    print("\n" + "█" * 60)
    print("SYNC TESTS (Blocking)")
    print("█" * 60)

    test_properties()
    test_sync_invoke()
    test_sync_stream()
    test_sync_context_manager()
    test_backward_compat_generate()
    test_default_client()

    # ===== ASYNC TESTS (Need asyncio) =====
    print("\n" + "█" * 60)
    print("ASYNC TESTS (Non-Blocking)")
    print("█" * 60)

    asyncio.run(test_async_ainvoke())
    asyncio.run(test_async_astream())
    asyncio.run(test_async_context_manager())
    asyncio.run(test_concurrent_requests())

    # ===== SUMMARY =====
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("\nREAD docs/SYNC_ASYNC_GUIDE.md for more details on sync vs async")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
