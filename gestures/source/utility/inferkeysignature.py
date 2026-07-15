"""Key-signature inference -- the algorithm now lives in common.keysignature.

Moved to the shared foundation (operator 2026-07-15) so analysis, gestures, and
generation infer key the same way from one home (A007). This module re-exports the
finder for compatibility; new code should import
`from common.keysignature import InferKeySignature, infer_key` directly. (The former
barok postgres debug CLI here was dead in serenda -- it connected to the 'barok'
database -- and was removed with the move.)
"""
from common.keysignature import InferKeySignature, infer_key  # noqa: F401  re-export
