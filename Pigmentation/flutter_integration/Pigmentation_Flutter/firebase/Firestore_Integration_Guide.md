# Proposed Firestore Integration

Proposed document path:

    users/{userId}/analyses/{analysisId}

The path is a proposal for coordination with Omayma
and the other model integration owners.

## Authentication

Use the authenticated user's actual UID.

Never trust an arbitrary UID received from an
unverified client or camera request.

## Analysis document

Each analysis session should have a unique analysis ID.

The unified integration layer owns the analysis document.

The Pigmentation module contributes only its
pigmentation field.

Use a server-generated timestamp for createdAt.

Do not overwrite the other model fields.

## Security

Enforce authenticated user ownership.

Validate session ownership and trusted inference origin.

Prevent unauthorized changes to model metadata and
validation flags.

Never embed Firebase Admin credentials in Flutter.

Do not store raw face photographs or base64 images.

## Development and production

Experimental results may be used in an authorized
development environment.

Production writes are not enabled by this package.

Security rules must be coordinated with the complete
Smart Mirror application and tested using the
Firebase Emulator before deployment.

No live Firebase database was accessed or modified.
