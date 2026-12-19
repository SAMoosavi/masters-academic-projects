/* Minimal WDM driver built freestanding with clang/lld (no WDK libs/headers).
 * Device: \Device\LabPidLookup, symlink \DosDevices\LabPidLookup
 * IOCTL 0x00222000 (FILE_DEVICE_UNKNOWN, function 0x800, METHOD_BUFFERED, ANY)
 * Input : ULONG pid; output: HANDLE opened in the requesting user's handle table.
 */
typedef unsigned char  UCHAR;
typedef unsigned short USHORT;
typedef unsigned int   ULONG;
typedef unsigned long long ULONG_PTR;
typedef int            NTSTATUS;
typedef int            LONG;
typedef int            int32_t;
typedef short          int16_t;
typedef unsigned int   ACCESS_MASK;
typedef void    *PVOID;
typedef PVOID    PEPROCESS;
typedef PVOID    POBJECT_TYPE;
typedef PVOID    HANDLE;

#define STATUS_SUCCESS           ((NTSTATUS)0x00000000)
#define NT_SUCCESS(s)            ((s) >= 0)
#define IRP_MJ_CREATE            0x00
#define IRP_MJ_CLOSE             0x02
#define IRP_MJ_DEVICE_CONTROL    0x0e
#define IRP_MJ_CLEANUP           0x12
#define FILE_DEVICE_UNKNOWN      0x00000022
#define PROCESS_ALL_ACCESS       0x001FFFFF
#define IO_NO_INCREMENT          0
#define DO_BUFFERED_IO           0x00000004
#define DO_DEVICE_INITIALIZING   0x00000080
#define KernelMode               0
#define UserMode                 1
#define OBJ_KERNEL_HANDLE        0x00000080

typedef struct _UNICODE_STRING {
    USHORT Length;
    USHORT MaximumLength;
    unsigned short *Buffer;
} UNICODE_STRING, *PUNICODE_STRING;

typedef struct _IO_STATUS_BLOCK {
    union { NTSTATUS Status; PVOID Pointer; };
    ULONG_PTR Information;
} IO_STATUS_BLOCK;

typedef struct _DRIVER_OBJECT {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    PVOID    DeviceObject;      /* 0x08 */
    ULONG    Flags;             /* 0x10 */
    PVOID    DriverStart;       /* 0x18 */
    ULONG    DriverSize;        /* 0x20 */
    PVOID    DriverSection;     /* 0x28 */
    PVOID    DriverExtension;   /* 0x30 */
    UNICODE_STRING DriverName;  /* 0x38 */
    PVOID    HardwareDatabase;  /* 0x48 */
    PVOID    FastIoDispatch;    /* 0x50 */
    PVOID    DriverInit;        /* 0x58 */
    PVOID    DriverStartIo;     /* 0x60 */
    PVOID    DriverUnload;      /* 0x68 */
    PVOID    MajorFunction[28]; /* 0x70 */
} DRIVER_OBJECT, *PDRIVER_OBJECT;

/* Only fields we touch. Offsets are stable on x64 Windows (Vista..11). */
typedef struct _DEVICE_OBJECT {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    int32_t  ReferenceCount;    /* 0x04 */
    PVOID    DriverObject;      /* 0x08 */
    PVOID    NextDevice;        /* 0x10 */
    PVOID    AttachedDevice;    /* 0x18 */
    PVOID    CurrentIrp;        /* 0x20 */
    PVOID    Timer;             /* 0x28 */
    ULONG    Flags;             /* 0x30 */
    ULONG    Characteristics;   /* 0x34 */
    PVOID    Vpb;               /* 0x38 */
    PVOID    DeviceExtension;   /* 0x40 */
} DEVICE_OBJECT, *PDEVICE_OBJECT;

typedef struct _IRP {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    PVOID    MdlAddress;        /* 0x08 */
    ULONG    Flags;             /* 0x10 */
    ULONG    Pad14;             /* 0x14 */
    union {                     /* 0x18 */
        PVOID SystemBuffer;
        PVOID MasterIrp;
    } AssociatedIrp;
    PVOID ThreadListEntry[2];   /* 0x20 */
    IO_STATUS_BLOCK IoStatus;   /* 0x30 */
    /* rest not needed */
} IRP, *PIRP;

typedef void (*PDRIVER_DISPATCH)(PDEVICE_OBJECT, PIRP);

/* ntoskrnl exports */
__declspec(dllimport) NTSTATUS IoCreateDevice(PDRIVER_OBJECT, ULONG, PUNICODE_STRING,
        ULONG, ULONG, UCHAR, PDEVICE_OBJECT *);
__declspec(dllimport) NTSTATUS IoCreateSymbolicLink(PUNICODE_STRING, PUNICODE_STRING);
__declspec(dllimport) void IoDeleteDevice(PDEVICE_OBJECT);
__declspec(dllimport) NTSTATUS IoDeleteSymbolicLink(PUNICODE_STRING);
__declspec(dllimport) void IoCompleteRequest(PIRP, UCHAR);
__declspec(dllimport) NTSTATUS PsLookupProcessByProcessId(HANDLE, PEPROCESS *);
__declspec(dllimport) void ObDereferenceObject(PVOID);
__declspec(dllimport) NTSTATUS ObOpenObjectByPointer(PVOID, ULONG, PVOID, ACCESS_MASK,
        POBJECT_TYPE, UCHAR, HANDLE *);
__declspec(dllimport) POBJECT_TYPE *PsProcessType;

static PDEVICE_OBJECT g_device = 0;
PVOID g_driver_anchor = (PVOID)&g_device;

static NTSTATUS DispatchCreateClose(PDEVICE_OBJECT dev, PIRP irp) {
    (void)dev;
    irp->IoStatus.Status = STATUS_SUCCESS;
    irp->IoStatus.Information = 0;
    IoCompleteRequest(irp, IO_NO_INCREMENT);
    return STATUS_SUCCESS;
}

static NTSTATUS DispatchIoctl(PDEVICE_OBJECT dev, PIRP irp) {
    NTSTATUS status;
    PEPROCESS process = 0;
    HANDLE out_handle = 0;
    ULONG pid;
    (void)dev;

    pid = *(ULONG *)irp->AssociatedIrp.SystemBuffer;

    status = PsLookupProcessByProcessId((HANDLE)(ULONG_PTR)pid, &process);
    if (!NT_SUCCESS(status)) {
        irp->IoStatus.Status = status;
        irp->IoStatus.Information = 0;
        IoCompleteRequest(irp, IO_NO_INCREMENT);
        return status;
    }

    /* KernelMode bypasses the access check; HandleAttributes=0 puts the handle
       in the requesting process's handle table so user mode can use it. */
    status = ObOpenObjectByPointer(process, 0, 0, PROCESS_ALL_ACCESS,
                                   *PsProcessType, KernelMode, &out_handle);
    ObDereferenceObject(process);

    if (NT_SUCCESS(status)) {
        *(HANDLE *)irp->AssociatedIrp.SystemBuffer = out_handle;
        irp->IoStatus.Information = sizeof(HANDLE);
    } else {
        irp->IoStatus.Information = 0;
    }
    irp->IoStatus.Status = status;
    IoCompleteRequest(irp, IO_NO_INCREMENT);
    return status;
}

static void DriverUnload(PDRIVER_OBJECT drv) {
    static UNICODE_STRING link = { 0 }; /* not used; unload below recreates literals */
    UNICODE_STRING sym;
    static const unsigned short sym_buf[] = L"\\DosDevices\\LabPidLookup";
    (void)drv; (void)link;
    sym.Buffer = (unsigned short *)sym_buf;
    sym.Length = (USHORT)(sizeof(sym_buf) - 2);
    sym.MaximumLength = (USHORT)sizeof(sym_buf);
    IoDeleteSymbolicLink(&sym);
    if (g_device)
        IoDeleteDevice(g_device);
}

NTSTATUS DriverEntry(PDRIVER_OBJECT drv, PUNICODE_STRING reg_path) {
    NTSTATUS status;
    static UNICODE_STRING dev_name;
    static UNICODE_STRING sym_name;
    static const unsigned short dev_buf[] = L"\\Device\\LabPidLookup";
    static const unsigned short sym_buf[] = L"\\DosDevices\\LabPidLookup";
    PDEVICE_OBJECT dev = 0;
    int i;
    (void)reg_path;

    dev_name.Buffer = (unsigned short *)dev_buf;
    dev_name.Length = (USHORT)(sizeof(dev_buf) - 2);
    dev_name.MaximumLength = (USHORT)sizeof(dev_buf);
    sym_name.Buffer = (unsigned short *)sym_buf;
    sym_name.Length = (USHORT)(sizeof(sym_buf) - 2);
    sym_name.MaximumLength = (USHORT)sizeof(sym_buf);

    drv->DriverUnload = (PVOID)DriverUnload;
    for (i = 0; i < 28; i++)
        drv->MajorFunction[i] = (PVOID)DispatchCreateClose;
    drv->MajorFunction[IRP_MJ_DEVICE_CONTROL] = (PVOID)DispatchIoctl;

    status = IoCreateDevice(drv, 0, &dev_name, FILE_DEVICE_UNKNOWN, 0, 0, &dev);
    if (!NT_SUCCESS(status))
        return status;
    dev->Flags = (dev->Flags | DO_BUFFERED_IO) & ~DO_DEVICE_INITIALIZING;
    g_device = dev;

    status = IoCreateSymbolicLink(&sym_name, &dev_name);
    if (!NT_SUCCESS(status)) {
        IoDeleteDevice(dev);
        g_device = 0;
        return status;
    }
    return STATUS_SUCCESS;
}
