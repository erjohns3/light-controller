socket_server = await asyncio.start_server(init_esp, '0.0.0.0', SOCKET_PORT)

esp = {
    'ground': '192.168.86.40',
    'basement': '192.168.86.42'
}


async def init_esp(reader, writer):
    id = await reader.read(1)
    print(f'Connected: {id}')

    writer.write(b'Hello, world!')
    await writer.drain()

    writer.close()
